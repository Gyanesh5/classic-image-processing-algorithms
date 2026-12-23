# 经典图像处理算法

> **这是 [daoyuli/classic-image-processing-algorithms](https://github.com/daoyuli/classic-image-processing-algorithms) 的学习 fork**（Gyanesh5）。上游正文（`cards/`、`concepts/`、下方索引）原样保留，只跟随 `upstream/main` 同步；本 fork 的增补全部放在独立路径，不与上游冲突：
>
> | 路径 | 内容 |
> |---|---|
> | [`notes/`](notes/) | OpenCV 课程学习笔记（Session 1–6 + 实操页 + 路线图），从个人知识库迁入；Obsidian wikilink 已改相对链接 |
> | [`examples/`](examples/README.md) | 可运行 Python 示例，每个目录对应一张算法卡，合成输入 + `assert` 自检，实际输出存 `output.txt` |
> | [`ERRATA.md`](ERRATA.md) | 用示例核对上游卡的记录：已验证 / 建议补充 / 建议更正 |
> | [`CHANGELOG-fork.md`](CHANGELOG-fork.md) | 本 fork 的变更清单 |
>
> 运行示例：`uv run --with opencv-python-headless --with numpy python examples/<card-id>/main.py`
>
> 同步上游：`git fetch upstream && git merge upstream/main`（增补路径与上游无重叠，不会冲突）

这是一个以数学原理为主、按图像任务组织的 Markdown 算法知识库，包含 17 章和 322 张算法卡，内容覆盖底层计算机视觉的各个方面。

每个算法卡包含问题与假设、数学定义、核心推导、解的性质、算法描述、参数与尺度、复杂度与数值问题、历史来源于关系、工程选型、失效场景、与其他算法关系等部分。

该仓库内容主要由AI创建，人工审核真实性，但内容繁多驳杂，可能会有原理性错误未被纠正。建议使用该仓库作为算法选型的初期辅助工具扩展选择面，再查阅感兴趣的相关算法文献进行深入了解。

<!-- BEGIN GENERATED INDEX -->

## 章节分类

| 章节 | 主题         | 说明                                       |
| ---- | ------------ | ------------------------------------------ |
| 01   | 采样与表示   | 采样、重建、插值、颜色、量化与 ISP         |
| 02   | 增强与色调   | 点变换、直方图、Retinex、动态范围与颜色    |
| 03   | 滤波         | 卷积、顺序统计、保边滤波、扩散与非局部先验 |
| 04   | 变换与多尺度 | Fourier、DCT、小波、金字塔与方向变换       |
| 05   | 边缘与特征   | 微分、尺度空间、角点、描述子、纹理与形状   |
| 06   | 几何与配准   | 投影几何、相机模型、鲁棒估计与拼接         |
| 07   | 运动与视频   | 光流、运动估计、背景建模与时序处理         |
| 08   | 复原与去噪   | 反卷积、正则化、稀疏、低秩与压缩伪影       |
| 09   | 超分辨率     | 多帧重建、MAP、示例学习与回归              |
| 10   | 修复与纹理   | PDE、patch 合成、块匹配与纹理优化          |
| 11   | 抠图与合成   | Alpha 方程、颜色线、梯度域与多频段融合     |
| 12   | 形态学       | 集合运算、距离、骨架、重建与分水岭         |
| 13   | 分割交界     | 阈值、聚类、活动轮廓、图割与超像素         |
| 14   | 立体与深度   | 极线几何、匹配代价、全局优化与 SGM         |
| 15   | 图像融合     | 多尺度分解、权重、梯度重建与融合评价       |
| 16   | 编辑与重定向 | 缝线、形变、颜色传播、样例合成             |
| 17   | 压缩与编码   | 预测、变换、量化、熵编码与率失真           |

## 算法索引

### 01 采样与表示

| ID    | 算法                                                                               |
| ----- | ---------------------------------------------------------------------------------- |
| 01-01 | [Bayer 最近邻去马赛克](cards/01-01-bayer-nearest-demosaicing.md)                    |
| 01-02 | [Bayer 双线性去马赛克](cards/01-02-bayer-bilinear-demosaicing.md)                   |
| 01-03 | [Malvar-He-Cutler 去马赛克](cards/01-03-malvar-he-cutler-demosaicing.md)            |
| 01-04 | [边缘导向 / 自适应去马赛克](cards/01-04-edge-directed-demosaicing.md)               |
| 01-05 | [重采样与插值：最近邻、双线性与双三次](cards/01-05-resampling-and-interpolation.md) |
| 01-06 | [Lanczos 插值](cards/01-06-lanczos-interpolation.md)                                |
| 01-07 | [NEDI 边缘导向插值](cards/01-07-nedi-edge-directed-interpolation.md)                |
| 01-08 | [DCCI 型方向立方插值（泛化构造）](cards/01-08-dcci-directional-interpolation.md)    |
| 01-09 | [超采样抗锯齿](cards/01-09-supersampling-antialiasing.md)                           |
| 01-10 | [Gamma、传递函数与线性光](cards/01-10-gamma-and-transfer-functions.md)              |
| 01-11 | [sRGB 传递函数与色彩管理](cards/01-11-srgb-and-color-management.md)                 |
| 01-12 | [标量量化](cards/01-12-scalar-quantization.md)                                      |
| 01-13 | [有序抖动](cards/01-13-ordered-dithering.md)                                        |
| 01-14 | [Floyd-Steinberg 误差扩散](cards/01-14-floyd-steinberg-error-diffusion.md)          |
| 01-15 | [蓝噪声半色调](cards/01-15-blue-noise-halftoning.md)                                |
| 01-16 | [RGB、HSV、YCbCr 与 Lab 转换](cards/01-16-color-space-conversions.md)               |
| 01-17 | [颜色校正矩阵与多项式颜色校正](cards/01-17-color-correction-matrix.md)              |
| 01-18 | [色域映射](cards/01-18-gamut-mapping.md)                                            |
| 01-19 | [位深扩展](cards/01-19-bit-depth-expansion.md)                                      |
| 01-20 | [黑电平校正](cards/01-20-black-level-correction.md)                                 |
| 01-21 | [坏点校正](cards/01-21-dead-pixel-correction.md)                                    |
| 01-22 | [镜头阴影与暗角校正](cards/01-22-vignetting-correction.md)                          |
| 01-23 | [色差校正](cards/01-23-chromatic-aberration-correction.md)                          |
| 01-24 | [像素合并](cards/01-24-pixel-binning.md)                                            |
| 01-25 | [噪声水平估计](cards/01-25-noise-level-estimation.md)                               |

### 02 增强与色调

| ID    | 算法                                                                        |
| ----- | --------------------------------------------------------------------------- |
| 02-01 | [对比度拉伸与分段线性变换](cards/02-01-contrast-stretching.md)               |
| 02-02 | [全局直方图均衡](cards/02-02-global-histogram-equalization.md)               |
| 02-03 | [自适应直方图均衡 AHE](cards/02-03-adaptive-histogram-equalization.md)       |
| 02-04 | [对比度受限自适应直方图均衡 CLAHE](cards/02-04-clahe.md)                     |
| 02-05 | [直方图规定化](cards/02-05-histogram-specification.md)                       |
| 02-06 | [对数变换与幂律变换](cards/02-06-log-and-power-law-transforms.md)            |
| 02-07 | [同态滤波](cards/02-07-homomorphic-filtering.md)                             |
| 02-08 | [Land Retinex](cards/02-08-land-retinex.md)                                  |
| 02-09 | [单尺度 Retinex SSR](cards/02-09-single-scale-retinex.md)                    |
| 02-10 | [多尺度 Retinex MSR](cards/02-10-multi-scale-retinex.md)                     |
| 02-11 | [MSRCR 多尺度 Retinex 颜色恢复](cards/02-11-msrcr.md)                        |
| 02-12 | [非锐化掩蔽](cards/02-12-unsharp-masking.md)                                 |
| 02-13 | [局部对比度增强](cards/02-13-local-contrast-enhancement.md)                  |
| 02-14 | [Reinhard 全局色调映射](cards/02-14-reinhard-tone-mapping.md)                |
| 02-15 | [Durand 双边滤波色调映射](cards/02-15-durand-bilateral-tone-mapping.md)      |
| 02-16 | [梯度域 HDR 色调映射](cards/02-16-gradient-domain-tone-mapping.md)           |
| 02-17 | [Debevec HDR 辐射度重建](cards/02-17-debevec-hdr-radiance-reconstruction.md) |
| 02-18 | [Mertens 曝光融合](cards/02-18-mertens-exposure-fusion.md)                   |
| 02-19 | [灰度世界白平衡](cards/02-19-gray-world-white-balance.md)                    |
| 02-20 | [Max-RGB 与 Shades-of-Gray](cards/02-20-max-rgb-shades-of-gray.md)           |
| 02-21 | [Reinhard 颜色迁移](cards/02-21-reinhard-color-transfer.md)                  |
| 02-22 | [直方图式颜色迁移](cards/02-22-histogram-color-transfer.md)                  |
| 02-23 | [最优传输颜色迁移](cards/02-23-optimal-transport-color-transfer.md)          |
| 02-24 | [本征图像分解去阴影](cards/02-24-intrinsic-image-shadow-removal.md)          |
| 02-25 | [LIME 低照度增强](cards/02-25-lime-low-light-enhancement.md)                 |
| 02-26 | [SRIE 低照度增强](cards/02-26-srie-low-light-enhancement.md)                 |
| 02-27 | [NPE 自然保持增强](cards/02-27-npe-natural-preserving-enhancement.md)        |
| 02-28 | [暗通道先验去雾](cards/02-28-dark-channel-prior-dehazing.md)                 |
| 02-29 | [Fattal 去雾](cards/02-29-fattal-dehazing.md)                                |
| 02-30 | [Berman 非局部去雾](cards/02-30-berman-nonlocal-dehazing.md)                 |
| 02-31 | [颜色衰减先验去雾](cards/02-31-color-attenuation-prior-dehazing.md)          |
| 02-32 | [水下颜色校正](cards/02-32-underwater-color-correction.md)                   |

### 03 滤波

| ID    | 算法                                                                                           |
| ----- | ---------------------------------------------------------------------------------------------- |
| 03-01 | [线性卷积滤波](cards/03-01-linear-convolution-filtering.md)                                     |
| 03-02 | [箱式滤波](cards/03-02-box-filtering.md)                                                        |
| 03-03 | [高斯滤波](cards/03-03-gaussian-filtering.md)                                                   |
| 03-04 | [可分离卷积](cards/03-04-separable-convolution.md)                                              |
| 03-05 | [中值滤波](cards/03-05-median-filtering.md)                                                     |
| 03-06 | [加权中值滤波](cards/03-06-weighted-median-filtering.md)                                        |
| 03-07 | [自适应中值滤波](cards/03-07-adaptive-median-filtering.md)                                      |
| 03-08 | [顺序统计滤波](cards/03-08-rank-order-filtering.md)                                             |
| 03-09 | [Kuwahara 滤波](cards/03-09-kuwahara-filtering.md)                                              |
| 03-10 | [Mean Shift 滤波](cards/03-10-mean-shift-filtering.md)                                          |
| 03-11 | [双边滤波](cards/03-11-bilateral-filtering.md)                                                  |
| 03-12 | [联合双边滤波](cards/03-12-joint-bilateral-filtering.md)                                        |
| 03-13 | [引导滤波（Guided Filter）](cards/03-13-guided-filter.md)                                       |
| 03-14 | [快速引导滤波（Fast Guided Filter）](cards/03-14-fast-guided-filter.md)                         |
| 03-15 | [梯度域引导滤波（Gradient-Domain Guided Filter）](cards/03-15-gradient-domain-guided-filter.md) |
| 03-16 | [加权最小二乘平滑（WLS）](cards/03-16-weighted-least-squares-smoothing.md)                      |
| 03-17 | [L0 平滑](cards/03-17-l0-smoothing.md)                                                          |
| 03-18 | [相对全变差平滑（RTV）](cards/03-18-relative-total-variation.md)                                |
| 03-19 | [Perona-Malik 各向异性扩散](cards/03-19-perona-malik-diffusion.md)                              |
| 03-20 | [相干增强扩散（CED）](cards/03-20-coherence-enhancing-diffusion.md)                             |
| 03-21 | [全变差 TV 滤波](cards/03-21-total-variation-filtering.md)                                      |
| 03-22 | [非局部均值 NLM](cards/03-22-non-local-means.md)                                                |
| 03-23 | [BM3D 块匹配协同滤波](cards/03-23-bm3d.md)                                                      |
| 03-24 | [Domain Transform 保边滤波](cards/03-24-domain-transform.md)                                    |
| 03-25 | [通用递归双边近似](cards/03-25-recursive-bilateral-filtering.md)                                |
| 03-26 | [Bilateral Grid](cards/03-26-bilateral-grid.md)                                                 |
| 03-27 | [Permutohedral Lattice](cards/03-27-permutohedral-lattice.md)                                   |
| 03-28 | [自适应单纯形聚合滤波](cards/03-28-adaptive-manifold-filter.md)                                 |
| 03-29 | [Steering Kernel Regression](cards/03-29-steering-kernel-regression.md)                         |
| 03-30 | [SUSAN 低层图像处理](cards/03-30-susan.md)                                                      |
| 03-31 | [矢量中值滤波](cards/03-31-vector-median-filtering.md)                                          |
| 03-32 | [Local Laplacian Filter](cards/03-32-local-laplacian-filter.md)                                 |
| 03-33 | [Fast Bilateral Solver](cards/03-33-fast-bilateral-solver.md)                                   |
| 03-34 | [Bilateral Texture Filtering](cards/03-34-bilateral-texture-filtering.md)                       |

### 04 变换与多尺度

| ID    | 算法                                                                              |
| ----- | --------------------------------------------------------------------------------- |
| 04-01 | [离散傅里叶变换 DFT](cards/04-01-discrete-fourier-transform.md)                    |
| 04-02 | [快速傅里叶变换 FFT](cards/04-02-fast-fourier-transform.md)                        |
| 04-03 | [离散余弦变换 DCT](cards/04-03-discrete-cosine-transform.md)                       |
| 04-04 | [离散小波变换 DWT](cards/04-04-discrete-wavelet-transform.md)                      |
| 04-05 | [小波包变换](cards/04-05-wavelet-packet-transform.md)                              |
| 04-06 | [Gabor 滤波器组](cards/04-06-gabor-filter-bank.md)                                 |
| 04-07 | [结构张量](cards/04-07-structure-tensor.md)                                        |
| 04-08 | [高斯金字塔](cards/04-08-gaussian-pyramid.md)                                      |
| 04-09 | [拉普拉斯金字塔](cards/04-09-laplacian-pyramid.md)                                 |
| 04-10 | [高斯差分 DoG](cards/04-10-difference-of-gaussians.md)                             |
| 04-11 | [Steerable Pyramid](cards/04-11-steerable-pyramid.md)                              |
| 04-12 | [Contourlet 变换](cards/04-12-contourlet-transform.md)                             |
| 04-13 | [Curvelet 变换](cards/04-13-curvelet-transform.md)                                 |
| 04-14 | [Shearlet 变换](cards/04-14-shearlet-transform.md)                                 |
| 04-15 | [经验模态分解 EMD](cards/04-15-empirical-mode-decomposition.md)                    |
| 04-16 | [Notch 滤波与周期噪声抑制](cards/04-16-notch-periodic-noise-filtering.md)          |
| 04-17 | [非下采样 Contourlet 变换 NSCT](cards/04-17-nonsubsampled-contourlet-transform.md) |
| 04-18 | [Ridgelet 变换](cards/04-18-ridgelet-transform.md)                                 |

### 05 边缘与特征

| ID          | 算法                                                                                                  |
| ----------- | ----------------------------------------------------------------------------------------------------- |
| 05-05       | [拉普拉斯边缘算子](cards/05-05-laplacian-edge-operator.md)                                             |
| 05-06       | [Laplacian of Gaussian](cards/05-06-laplacian-of-gaussian.md)                                          |
| 05-07       | [Canny 边缘检测](cards/05-07-canny-edge-detection.md)                                                  |
| 05-08       | [Marr-Hildreth 边缘检测](cards/05-08-marr-hildreth-edge-detection.md)                                  |
| 05-09       | [零交叉检测](cards/05-09-zero-crossing-detection.md)                                                   |
| 05-10       | [相位一致性](cards/05-10-phase-congruency.md)                                                          |
| 05-11       | [脊线检测](cards/05-11-ridge-detection.md)                                                             |
| 05-12       | [Hough 直线变换](cards/05-12-hough-line-transform.md)                                                  |
| 05-13       | [Hough 圆与椭圆变换](cards/05-13-hough-circle-ellipse-transform.md)                                    |
| 05-14       | [广义 Hough 变换](cards/05-14-generalized-hough-transform.md)                                          |
| 05-15       | [LSD 线段检测](cards/05-15-line-segment-detector.md)                                                   |
| 05-16       | [EDlines 线段检测](cards/05-16-edlines.md)                                                             |
| 05-17       | [Harris 角点](cards/05-17-harris-corner-detector.md)                                                   |
| 05-18       | [Shi-Tomasi 角点](cards/05-18-shi-tomasi-corner-detector.md)                                           |
| 05-19       | [FAST 角点](cards/05-19-fast-corner-detector.md)                                                       |
| 05-20       | [Hessian blob 检测](cards/05-20-hessian-blob-detection.md)                                             |
| 05-21       | [MSER](cards/05-21-mser.md)                                                                            |
| 05-22       | [SIFT](cards/05-22-sift.md)                                                                            |
| 05-23       | [SURF](cards/05-23-surf.md)                                                                            |
| 05-24       | [ORB](cards/05-24-orb.md)                                                                              |
| 05-25       | [BRISK](cards/05-25-brisk.md)                                                                          |
| 05-26       | [AKAZE](cards/05-26-akaze.md)                                                                          |
| 05-27       | [BRIEF 与 FREAK 二进制描述子](cards/05-27-brief-freak.md)                                              |
| 05-28       | [方向梯度直方图 HOG](cards/05-28-hog.md)                                                               |
| 05-29       | [局部二值模式 LBP](cards/05-29-lbp.md)                                                                 |
| 05-30       | [GLOH 与 DAISY 局部描述子](cards/05-30-gloh-daisy.md)                                                  |
| 05-31       | [Moravec 角点检测](cards/05-31-moravec-corner.md)                                                      |
| 05-32       | [KAZE 非线性尺度空间](cards/05-32-kaze.md)                                                             |
| 05-33       | [灰度共生矩阵 GLCM](cards/05-33-glcm.md)                                                               |
| 05-34       | [Tamura 纹理特征](cards/05-34-tamura-texture.md)                                                       |
| 05-35       | [自相关纹理分析](cards/05-35-autocorrelation-texture.md)                                               |
| 05-36       | [Hu 不变矩](cards/05-36-hu-moments.md)                                                                 |
| 05-37       | [Zernike 矩](cards/05-37-zernike-moments.md)                                                           |
| 05-38       | [Fourier 描述子](cards/05-38-fourier-descriptors.md)                                                   |
| 05-39       | [形状上下文 Shape Context](cards/05-39-shape-context.md)                                               |
| EDGE-DIFF-1 | [一阶边缘差分算子：Roberts、Prewitt、Sobel 与 Scharr](cards/EDGE-DIFF-1-first-order-edge-operators.md) |

### 06 几何与配准

| ID    | 算法                                                                           |
| ----- | ------------------------------------------------------------------------------ |
| 06-01 | [仿射变换](cards/06-01-affine-transformation.md)                                |
| 06-02 | [单应性变换](cards/06-02-homography.md)                                         |
| 06-03 | [镜头径向与切向畸变模型](cards/06-03-lens-distortion-model.md)                  |
| 06-04 | [张正友相机标定](cards/06-04-zhang-camera-calibration.md)                       |
| 06-05 | [RANSAC](cards/06-05-ransac.md)                                                 |
| 06-06 | [Levenberg-Marquardt](cards/06-06-levenberg-marquardt.md)                       |
| 06-07 | [Bundle Adjustment](cards/06-07-bundle-adjustment.md)                           |
| 06-08 | [相位相关配准](cards/06-08-phase-correlation-registration.md)                   |
| 06-09 | [Lucas-Kanade 图像配准](cards/06-09-lucas-kanade-image-registration.md)         |
| 06-10 | [ECC 图像配准](cards/06-10-ecc-image-registration.md)                           |
| 06-11 | [特征匹配与 FLANN](cards/06-11-feature-matching-flann.md)                       |
| 06-12 | [柱面 / 球面投影](cards/06-12-cylindrical-spherical-projection.md)              |
| 06-13 | [全景拼接流水线](cards/06-13-panorama-stitching-pipeline.md)                    |
| 06-14 | [Graph Cut 接缝选择](cards/06-14-graph-cut-seam-selection.md)                   |
| 06-15 | [图像矫正与极线校正](cards/06-15-image-rectification-epipolar-rectification.md) |
| 06-16 | [互信息图像配准](cards/06-16-mutual-information-registration.md)                |
| 06-17 | [薄板样条 TPS 变形](cards/06-17-thin-plate-spline-warping.md)                   |
| 06-18 | [Beier-Neely 图像变形](cards/06-18-beier-neely-image-warping.md)                |

### 07 运动与视频

| ID    | 算法                                                                   |
| ----- | ---------------------------------------------------------------------- |
| 07-01 | [Horn-Schunck 光流](cards/07-01-horn-schunck-optical-flow.md)           |
| 07-02 | [Lucas-Kanade 光流](cards/07-02-lucas-kanade-optical-flow.md)           |
| 07-03 | [金字塔 Lucas-Kanade](cards/07-03-pyramidal-lucas-kanade.md)            |
| 07-04 | [Black-Anandan 鲁棒光流](cards/07-04-black-anandan-optical-flow.md)     |
| 07-05 | [TV-L1 光流](cards/07-05-tv-l1-optical-flow.md)                         |
| 07-06 | [Farneback 稠密光流](cards/07-06-farneback-dense-optical-flow.md)       |
| 07-07 | [DIS 稠密光流](cards/07-07-dis-dense-optical-flow.md)                   |
| 07-08 | [块匹配运动估计](cards/07-08-block-matching-motion-estimation.md)       |
| 07-09 | [3DRS 运动估计](cards/07-09-3drs-motion-estimation.md)                  |
| 07-10 | [高斯混合背景建模](cards/07-10-gaussian-mixture-background-modeling.md) |
| 07-11 | [帧差法](cards/07-11-frame-differencing.md)                             |
| 07-12 | [时域平均与中值](cards/07-12-temporal-average-median.md)                |
| 07-13 | [视频稳定](cards/07-13-video-stabilization.md)                          |
| 07-14 | [经典视频超分辨率](cards/07-14-classic-video-super-resolution.md)       |
| 07-15 | [传统帧插值](cards/07-15-motion-compensated-frame-interpolation.md)     |
| 07-16 | [卷帘快门校正](cards/07-16-rolling-shutter-correction.md)               |
| 07-17 | [Brox 变分光流](cards/07-17-brox-variational-optical-flow.md)           |
| 07-18 | [VBM3D](cards/07-18-vbm3d.md)                                           |

### 08 复原与去噪

| ID    | 算法                                                                    |
| ----- | ----------------------------------------------------------------------- |
| 08-01 | [逆滤波](cards/08-01-inverse-filtering.md)                               |
| 08-02 | [Wiener 反卷积](cards/08-02-wiener-deconvolution.md)                     |
| 08-03 | [约束最小二乘复原](cards/08-03-constrained-least-squares-restoration.md) |
| 08-04 | [Richardson-Lucy 反卷积](cards/08-04-richardson-lucy-deconvolution.md)   |
| 08-05 | [盲反卷积](cards/08-05-blind-deconvolution.md)                           |
| 08-06 | [全变差图像复原](cards/08-06-total-variation-restoration.md)             |
| 08-07 | [小波收缩去噪](cards/08-07-wavelet-shrinkage-denoising.md)               |
| 08-08 | [K-SVD](cards/08-08-ksvd.md)                                             |
| 08-09 | [稀疏编码](cards/08-09-sparse-coding.md)                                 |
| 08-10 | [字典学习](cards/08-10-dictionary-learning.md)                           |
| 08-11 | [EPLL](cards/08-11-epll.md)                                              |
| 08-12 | [WNNM](cards/08-12-wnnm.md)                                              |
| 08-13 | [低秩图像复原](cards/08-13-low-rank-image-restoration.md)                |
| 08-14 | [自适应开关中值去噪](cards/08-14-adaptive-switch-median.md)              |
| 08-15 | [JPEG 去块效应](cards/08-15-jpeg-deblocking.md)                          |
| 08-16 | [条带噪声去除](cards/08-16-stripe-noise-removal.md)                      |
| 08-17 | [传统去雨层分离](cards/08-17-traditional-deraining.md)                   |
| 08-18 | [传统去雪与去反光](cards/08-18-snow-and-reflection-removal.md)           |
| 08-19 | [Anscombe 变换](cards/08-19-anscombe-transform.md)                       |
| 08-20 | [NL-Bayes](cards/08-20-nl-bayes.md)                                      |

### 09 超分辨率

| ID    | 算法                                                                             |
| ----- | -------------------------------------------------------------------------------- |
| 09-01 | [迭代反投影超分辨率](cards/09-01-iterative-back-projection.md)                    |
| 09-02 | [POCS 凸集投影超分辨率](cards/09-02-projection-onto-convex-sets.md)               |
| 09-03 | [MAP 超分辨率](cards/09-03-map-super-resolution.md)                               |
| 09-04 | [示例学习超分辨率](cards/09-04-example-based-super-resolution.md)                 |
| 09-05 | [邻域嵌入超分辨率](cards/09-05-neighbor-embedding-super-resolution.md)            |
| 09-06 | [稀疏编码超分辨率](cards/09-06-sparse-coding-super-resolution.md)                 |
| 09-07 | [锚点邻域回归超分辨率](cards/09-07-anchored-neighborhood-regression.md)           |
| 09-08 | [自示例超分辨率](cards/09-08-self-exemplar-super-resolution.md)                   |
| 09-09 | [RAISR 哈希局部回归超分辨率](cards/09-09-raisr.md)                                |
| 09-10 | [多帧移位相加超分辨率](cards/09-10-multi-frame-shift-and-add.md)                  |
| 09-11 | [鲁棒多帧超分辨率](cards/09-11-robust-multi-frame-super-resolution.md)            |
| 09-12 | [盲超分辨率与模糊核估计](cards/09-12-blind-super-resolution-kernel-estimation.md) |
| 09-13 | [频域多帧超分辨率](cards/09-13-frequency-domain-multi-frame-super-resolution.md)  |
| 09-14 | [联合双边上采样](cards/09-14-joint-bilateral-upsampling.md)                       |

### 10 修复与纹理

| ID    | 算法                                                                |
| ----- | ------------------------------------------------------------------- |
| 10-01 | [调和插值修复](cards/10-01-harmonic-inpainting.md)                   |
| 10-02 | [双调和插值修复](cards/10-02-biharmonic-inpainting.md)               |
| 10-03 | [全变差图像修补](cards/10-03-total-variation-inpainting.md)          |
| 10-04 | [PDE 耦合修复](cards/10-04-pde-coupled-inpainting.md)                |
| 10-05 | [Criminisi 示例修复](cards/10-05-criminisi-exemplar-inpainting.md)   |
| 10-06 | [Efros-Leung 纹理合成](cards/10-06-efros-leung-texture-synthesis.md) |
| 10-07 | [Image Quilting](cards/10-07-image-quilting.md)                      |
| 10-08 | [Graph Cut 纹理合成](cards/10-08-graph-cut-texture-synthesis.md)     |
| 10-09 | [Patch-Based Synthesis](cards/10-09-patch-based-synthesis.md)        |
| 10-10 | [PatchMatch](cards/10-10-patchmatch.md)                              |
| 10-11 | [Coherent Synthesis](cards/10-11-coherent-synthesis.md)              |
| 10-12 | [稀疏表示修补](cards/10-12-sparse-representation-inpainting.md)      |
| 10-13 | [低秩修补](cards/10-13-low-rank-inpainting.md)                       |
| 10-14 | [非局部修补](cards/10-14-nonlocal-inpainting.md)                     |
| 10-15 | [结构感知修补](cards/10-15-structure-aware-inpainting.md)            |
| 10-16 | [Texture Optimization](cards/10-16-texture-optimization.md)          |

### 11 抠图与合成

| ID    | 算法                                                                             |
| ----- | -------------------------------------------------------------------------------- |
| 11-01 | [色键抠图](cards/11-01-chroma-key-matting.md)                                     |
| 11-02 | [Difference Matting](cards/11-02-difference-matting.md)                           |
| 11-03 | [Bayesian Matting](cards/11-03-bayesian-matting.md)                               |
| 11-04 | [Closed-Form Matting](cards/11-04-closed-form-matting.md)                         |
| 11-05 | [Poisson Matting](cards/11-05-poisson-matting.md)                                 |
| 11-06 | [Robust Matting](cards/11-06-robust-matting.md)                                   |
| 11-07 | [KNN Matting](cards/11-07-knn-matting.md)                                         |
| 11-08 | [Spectral Matting](cards/11-08-spectral-matting.md)                               |
| 11-09 | [Alpha 混合](cards/11-09-alpha-compositing.md)                                    |
| 11-10 | [Feather Blending](cards/11-10-feather-blending.md)                               |
| 11-11 | [拉普拉斯金字塔融合](cards/11-11-laplacian-pyramid-blending.md)                   |
| 11-12 | [Multiband Blending](cards/11-12-multiband-blending.md)                           |
| 11-13 | [Poisson Image Editing](cards/11-13-poisson-image-editing.md)                     |
| 11-14 | [Mixed Gradient Poisson Editing](cards/11-14-mixed-gradient-poisson-editing.md)   |
| 11-15 | [Screened Poisson Reconstruction](cards/11-15-screened-poisson-reconstruction.md) |
| 11-16 | [Membrane Interpolation](cards/11-16-membrane-interpolation.md)                   |
| 11-17 | [WLS 图像混合](cards/11-17-wls-image-blending.md)                                 |
| 11-18 | [Guided Filter 抠图](cards/11-18-guided-filter-matting.md)                        |
| 11-19 | [颜色线图传播抠图](cards/11-19-information-flow-matting.md)                       |
| 11-20 | [Global Sampling Matting](cards/11-20-global-sampling-matting.md)                 |

### 12 形态学

| ID    | 算法                                                              |
| ----- | ----------------------------------------------------------------- |
| 12-01 | [腐蚀与膨胀](cards/12-01-erosion-and-dilation.md)                  |
| 12-02 | [开运算与闭运算](cards/12-02-opening-and-closing.md)               |
| 12-03 | [形态学边界提取](cards/12-03-morphological-boundary-extraction.md) |
| 12-04 | [顶帽与黑帽变换](cards/12-04-top-hat-and-black-hat.md)             |
| 12-05 | [Hit-or-Miss 变换](cards/12-05-hit-or-miss-transform.md)           |
| 12-06 | [骨架与中轴](cards/12-06-skeleton-and-medial-axis.md)              |
| 12-07 | [距离变换](cards/12-07-distance-transform.md)                      |
| 12-08 | [分水岭变换](cards/12-08-watershed-transform.md)                   |
| 12-09 | [形态学重建](cards/12-09-morphological-reconstruction.md)          |
| 12-10 | [开运算重建](cards/12-10-opening-by-reconstruction.md)             |
| 12-11 | [测地膨胀](cards/12-11-geodesic-dilation.md)                       |
| 12-12 | [Granulometry](cards/12-12-granulometry.md)                        |
| 12-13 | [自适应形态学](cards/12-13-adaptive-morphology.md)                 |
| 12-14 | [连通域标记](cards/12-14-connected-component-labeling.md)          |

### 13 分割交界

| ID    | 算法                                                               |
| ----- | ------------------------------------------------------------------ |
| 13-01 | [Otsu 阈值分割](cards/13-01-otsu-thresholding.md)                   |
| 13-02 | [迭代阈值法](cards/13-02-iterative-thresholding.md)                 |
| 13-03 | [K-means 颜色聚类](cards/13-03-kmeans-color-clustering.md)          |
| 13-04 | [Mean Shift 分割](cards/13-04-mean-shift-segmentation.md)           |
| 13-05 | [SLIC 超像素](cards/13-05-slic-superpixels.md)                      |
| 13-06 | [区域生长](cards/13-06-region-growing.md)                           |
| 13-07 | [分裂合并法](cards/13-07-split-and-merge.md)                        |
| 13-08 | [Normalized Cut](cards/13-08-normalized-cut.md)                     |
| 13-09 | [Graph Cuts 分割](cards/13-09-graph-cuts.md)                        |
| 13-10 | [GrabCut](cards/13-10-grabcut.md)                                   |
| 13-11 | [Random Walker](cards/13-11-random-walker.md)                       |
| 13-12 | [Felzenszwalb 图分割](cards/13-12-felzenszwalb-segmentation.md)     |
| 13-13 | [Snake 主动轮廓](cards/13-13-snake-active-contour.md)               |
| 13-14 | [Geodesic Active Contours](cards/13-14-geodesic-active-contours.md) |
| 13-15 | [水平集方法](cards/13-15-level-set-method.md)                       |
| 13-16 | [Chan-Vese 模型](cards/13-16-chan-vese.md)                          |
| 13-17 | [谱聚类](cards/13-17-spectral-clustering.md)                        |

### 14 立体与深度

| ID    | 算法                                                               |
| ----- | ------------------------------------------------------------------ |
| 14-01 | [块匹配立体](cards/14-01-block-matching-stereo.md)                  |
| 14-02 | [动态规划立体匹配](cards/14-02-dynamic-programming-stereo.md)       |
| 14-03 | [Graph Cuts 立体匹配](cards/14-03-graph-cuts-stereo.md)             |
| 14-04 | [Belief Propagation 立体](cards/14-04-belief-propagation-stereo.md) |
| 14-05 | [Semi-Global Matching](cards/14-05-semi-global-matching.md)         |
| 14-06 | [Census 变换与代价聚合](cards/14-06-census-stereo.md)               |
| 14-07 | [平面扫描](cards/14-07-plane-sweeping.md)                           |
| 14-08 | [视差后处理与亚像素细化](cards/14-08-disparity-refinement.md)       |

### 15 图像融合

| ID    | 算法                                                                        |
| ----- | --------------------------------------------------------------------------- |
| 15-01 | [拉普拉斯金字塔多曝光融合](cards/15-01-laplacian-pyramid-exposure-fusion.md) |
| 15-02 | [小波图像融合](cards/15-02-wavelet-image-fusion.md)                          |
| 15-03 | [PCA 图像融合](cards/15-03-pca-image-fusion.md)                              |
| 15-04 | [Guided Filter 图像融合](cards/15-04-guided-filter-image-fusion.md)          |
| 15-05 | [多聚焦图像融合](cards/15-05-multi-focus-image-fusion.md)                    |
| 15-06 | [多曝光图像融合](cards/15-06-multi-exposure-image-fusion.md)                 |
| 15-07 | [梯度域图像融合](cards/15-07-gradient-domain-image-fusion.md)                |
| 15-08 | [Curvelet / Contourlet 融合](cards/15-08-curvelet-contourlet-fusion.md)      |
| 15-09 | [结构相似性融合评分](cards/15-09-structural-similarity-fusion-score.md)      |
| 15-10 | [图像融合参考指标 QAB/F](cards/15-10-qabf-fusion-metric.md)                  |

### 16 编辑与重定向

| ID    | 算法                                                                  |
| ----- | --------------------------------------------------------------------- |
| 16-01 | [接缝裁剪 Seam Carving](cards/16-01-seam-carving.md)                   |
| 16-02 | [前向能量接缝裁剪](cards/16-02-forward-energy-seam-carving.md)         |
| 16-03 | [形变式图像重定向](cards/16-03-warping-image-retargeting.md)           |
| 16-04 | [图像形变 Morphing](cards/16-04-image-morphing.md)                     |
| 16-05 | [基于优化的交互式上色](cards/16-05-optimization-based-colorization.md) |
| 16-06 | [Image Analogies](cards/16-06-image-analogies.md)                      |
| 16-07 | [纹理迁移 Texture Transfer](cards/16-07-texture-transfer.md)           |
| 16-08 | [Image Melding](cards/16-08-image-melding.md)                          |

### 17 压缩与编码

| ID    | 算法                                                        |
| ----- | ----------------------------------------------------------- |
| 17-01 | [PCM / DPCM](cards/17-01-pcm-dpcm.md)                        |
| 17-02 | [游程编码](cards/17-02-run-length-encoding.md)               |
| 17-03 | [Huffman 编码](cards/17-03-huffman-coding.md)                |
| 17-04 | [算术编码](cards/17-04-arithmetic-coding.md)                 |
| 17-05 | [LZW 编码](cards/17-05-lzw-coding.md)                        |
| 17-06 | [矢量量化](cards/17-06-vector-quantization.md)               |
| 17-07 | [JPEG DCT 编码](cards/17-07-jpeg-dct-coding.md)              |
| 17-08 | [JPEG 2000 小波编码](cards/17-08-jpeg2000-wavelet-coding.md) |
| 17-09 | [EZW 嵌入式小波编码](cards/17-09-ezw.md)                     |
| 17-10 | [SPIHT 分层树集合编码](cards/17-10-spiht.md)                 |
| 17-11 | [感知量化](cards/17-11-perceptual-quantization.md)           |
| 17-12 | [去块滤波](cards/17-12-deblocking-filter.md)                 |
| 17-13 | [色度子采样](cards/17-13-chroma-subsampling.md)              |
| 17-14 | [比特分配](cards/17-14-bit-allocation.md)                    |
