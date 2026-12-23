---
title: OpenCV CUDA HoughCircles 与 CPU 结果不一致的根因
source_vault: NoteZone/concepts/opencv-cuda-houghcircles-cpu-mismatch.md
source_mtime: 2026-12-22T15:19
tags: [opencv, cuda, cv, error-analysis]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-cuda-houghcircles-cpu-mismatch.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

同一张图、同一组参数，`cv::HoughCircles` 能稳定检出的圆，`cv::cuda::HoughCirclesDetector` 时灵时不灵：图 A 成功率 0%，图 B 成功率 100%。差别出在半径估计这一步：CPU 把每个像素的距离分进 0.2px 宽的细 bin，再用 10 个 bin 的滑动窗口累加后和阈值比；CUDA 分进 1px 宽的整数 bin，直接拿单个 bin 的计数和阈值比。累加器分辨率 `dp` 带来的 0–2px 圆心偏移，会让距离分布摊到相邻 bin 里。窗口累加能把摊开的部分收回来，单 bin 收不回来，于是同一个阈值 50 在 CPU 上刚好过，在 CUDA 上刚好不过。

本文按 OpenCV 4.x 源码（2026-12 核对）逐段对照两个实现，用诊断数据定位差异发生在哪一步，并给出 CUDA 阈值的估算方法。

## 术语

- **霍夫圆检测（Hough Circles，`HOUGH_GRADIENT` 方法）**：沿每个边缘像素的梯度方向投票找圆心，再对每个候选圆心统计边缘像素的距离分布来定半径。
- **累加器（accumulator）**：存投票数的二维网格，格子边长为 `dp` 像素。`dp=2.0` 表示一个格子对应原图 2×2 像素。
- **bin**：直方图的一个区间。半径直方图里，一个 bin 对应一段距离范围。
- **圆心偏移**：累加器格点与真实圆心的距离。格子越粗（`dp` 越大），偏移上限越大，最大约 `dp` 像素。
- **CPU 版**：`opencv/modules/imgproc/src/hough.cpp` 的 `HoughCirclesGradient()`。
- **CUDA 版**：`opencv_contrib/modules/cudaimgproc/src/cuda/hough_circles.cu` 与同目录 `hough_circles.cpp`（host 端）。

## 算法对照

两个实现的前四步一致，差异集中在第五步半径估计和第六步去重。

### 第一步：边缘图

对灰度图做 Sobel 求梯度 `dx`、`dy`，再把梯度图送进 Canny（`cannyThreshold/2` 为低阈值，`cannyThreshold` 为高阈值）得到边缘二值图。CPU 在 `HoughCirclesGradient()` 里直接做，CUDA 在 host 端用 `cv::cuda::SobelFilter` 与 `cv::cuda::CannyEdgeDetector` 做。

诊断对比：圆环区域两版边缘图只差 4 个像素，梯度方向只差 2 个像素。这一步不是差异来源。

### 第二步：累加器投票

对每个边缘像素，沿梯度正反两个方向，从 `minRadius` 步进到 `maxRadius`，每一步给到达的累加器格点加 1。两版都用 10 位定点数（坐标乘 1024 存整数，避免浮点累计误差）：

```cpp
// CPU hough.cpp — HoughCirclesAccumInvoker
int sx = cvRound((vx * idp) * 1024 / mag);      // idp = 1/dp
int x0 = cvRound((pt.x * idp) * 1024);
for (int r = minRadius; r <= maxRadius; x1 += sx, y1 += sy, r++) {
    int x2 = x1 >> 10, y2 = y1 >> 10;
    adataLocal[y2 * astep + x2]++;
}

// CUDA hough_circles.cu — circlesAccumCenters
int sx = __float2int_rn((vx * idp) * ONE / mag);   // ONE = 1 << 10
int x0 = __float2int_rn((x * idp) * ONE);
for (int r = minRadius; r <= maxRadius; x1 += sx, y1 += sy, ++r) {
    ::atomicAdd(accum.ptr((y1 >> SHIFT) + 1) + (x1 >> SHIFT) + 1, 1);
}
```

差别只有两处：舍入函数（`cvRound` 四舍五入，`__float2int_rn` 银行家舍入）和并发写法（线程本地累加后合并，对 GPU `atomicAdd`）。用 Python 复现投票过程，逐项替换边缘图来源、Sobel 来源、舍入方式，四种组合的累加器峰值都在 99–102。这一步也不是差异来源。

### 第三步：圆心局部极大值

两版的判定条件逐字相同：当前格点值大于阈值，且大于左邻、上邻，大于等于右邻、下邻。不等号一侧严格一侧不严格，是为了相邻两个等值格点只选一个。

CPU 随后按累加器值降序排序，再做 `minDist` 圆心去重。CUDA 不排序，用空间网格做 `minDist` 去重（`minDist_ > 1` 时才做）。

### 第四步：圆心坐标换算

格点坐标乘 `dp` 取格心，两版相同：`(x + 0.5) * dp`。

### 第五步：半径估计——差异在这里

对每个候选圆心，统计所有边缘像素到它的距离，画直方图，从峰的位置读半径。

**CPU**（`HoughCircleEstimateRadiusInvoker`）：bin 宽 `dp/10`，`[minRadius, maxRadius]` 范围内有 `(maxRadius - minRadius) / dp × 10` 个 bin。峰值检测用 10 个 bin 的滑动窗口，窗口宽度等于一个 `dp`。过阈值的对象是**窗口累加值**：

```cpp
// CPU hough.cpp
const int nBinsPerDr = 10;
int nBins = cvRound((maxRadius - minRadius) / dr * nBinsPerDr);   // dr = dp
for (int j = nBins - 1; j > 0; j--) {
    if (bins[j]) {
        int upbin = j, curCount = 0;
        for (; j > upbin - nBinsPerDr && j >= 0; j--)
            curCount += bins[j];                                   // 10 个 bin 累加
        float rCur = (upbin + j) / 2.f / nBinsPerDr * dr + minRadius;
        if (curCount > accThreshold && curCount * rBest >= maxCount * rCur) {
            rBest = rCur; maxCount = curCount;
        }
    }
}
if (maxCount > accThreshold)  // 窗口累加值过阈值才输出
```

**CUDA**（`circlesAccumRadius` kernel）：bin 宽 1 像素，`histSize = maxRadius - minRadius + 1` 个 bin。峰值检测是 3 个 bin 的局部极大值，过阈值的对象是**单个 bin 的计数**：

```cpp
// CUDA hough_circles.cu
const int r = __float2int_rn(rad - minRadius);      // 1px 整数 bin
Emulation::smem::atomicAdd(&smem[r + 1], 1);
...
const int curVotes = smem[i + 1];
if (curVotes >= threshold && curVotes > smem[i] && curVotes >= smem[i + 2]) {
    circles[ind] = make_float3(cx, cy, i + minRadius);   // 整数半径
}
```

| | CPU | CUDA |
|---|---|---|
| bin 宽度 | `dp/10`（`dp=2.0` 时 0.2px） | 1px |
| `[16, 20]` 的 bin 数 | 20 | 5 |
| 过阈值的量 | 10-bin 窗口累加值 | 单 bin 计数 |
| 窗口覆盖的距离范围 | `dp`（2px） | 无窗口 |
| 半径精度 | `dp/20` | 1px |
| 一个圆心输出几个圆 | 1 个（窗口取最优） | 多个（每个局部极大值一个） |

### 第六步：去重

CPU 做两轮 `minDist` 去重，半径估计前对圆心做一轮，半径估计后对圆做一轮（`RemoveOverlaps`）。CUDA 只在半径估计前做一轮，估计后不再去重，所以一个圆心可能吐出几个不同半径的同心圆。这是 OpenCV issue [#7830](https://github.com/opencv/opencv/issues/7830)（2016 年至今 Open）报告的现象。

## 圆心偏移怎么让单 bin 峰值跌下去

累加器格子边长是 `dp` 像素，格点和真实圆心最多差 `dp`（`dp=2.0` 时 2px）。候选圆心偏了 δ，圆周上各点到它的距离就不再是同一个 r，而是 `r + δ·cosθ`（θ 是该点相对偏移方向的方位角）。距离散开成宽度约 2δ 的区间。

下面三张直方图是诊断脚本的实测数据（`dp=2.0`，`[16, 20]`，阈值 50）：

![CUDA 半径直方图：圆心偏移 2px 让峰值从 51 跌到 35](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/12/hough-cuda-radius-histogram.png)

图 A 的真实圆心 (183, 147) 上，距离集中在 18px 那个 bin，计数 51，过阈值。CUDA 找到的最近圆心 (185, 147) 偏了 2px，130 个边缘像素摊到五个 bin 里 `[35, 21, 21, 26, 22]`，峰值 35，不过阈值。图 B 的圆心恰好落在格点上，偏移 0，峰值 69，两版都过。

把同一组 130 个像素分别按两版的方法处理，看窗口和单 bin 的差别：

![CPU 滑动窗口与 CUDA 单 bin 在圆心偏移下的峰值对比](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/12/hough-cpu-window-vs-cuda-bin.png)

上排是 CPU 的 0.2px 细 bin 加 10-bin 窗口累加，下排是 CUDA 的 1px bin。圆心不偏时，窗口累加峰值 130，单 bin 峰值 126，两者相当。圆心偏 2px 时，窗口累加峰值 69，单 bin 峰值 32。窗口也不是不受影响，只是损失小一些：从 130 到 69 是 −47%，从 126 到 32 是 −75%。实测数据里对应的数是 51 对 35，方向和量级一致。

所以阈值 50 在 CPU 上的余量是「偏移 2px 后还剩一点点」，在 CUDA 上是「偏移 2px 就掉下去」。哪张图能过、哪张不能，取决于真实圆心离格点多远，换一个载体就变，调 `dp` 也救不了：`dp=1.5` 图 A 过图 B 不过，`dp=2.0` 反过来。

`dp=1.0` 时偏移上限降到 1px，但累加器峰值反而更低（36–39）：`idp = 1/dp = 1`，相邻半径的投票落在不同格点，不像 `dp=2.0` 时相邻两步可能落同一格叠加。两版都不过。

## 诊断方法

排查这类「GPU 版和 CPU 版结果不一样」的问题，有效的路子是逐阶段比对中间量，直到找到第一个分叉点：

1. 先排除预处理：对比两版的灰度图、模糊图、边缘图，算像素差。
2. 统计现象：同一张图重复 50 轮，记录两版各自的成败。
3. 扫参数找规律：降阈值、降 Canny 阈值、换 `dp`，看哪些参数能让失败的那张图通过，哪些让通过的失败。参数之间出现「跷跷板」（这张过了那张不过），说明成败取决于几何位置而非参数量级。
4. 测函数级峰值：对每张图扫描阈值，找两版各自能通过的最高阈值。A 图 CPU 84 对 CUDA 26，B 图 100 对 69。差距 3.2 倍对 1.4 倍，说明有一张图在 CUDA 上额外丢了一大截。
5. 复现中间步骤：用 Python 按源码逻辑重写累加器投票，逐项替换输入（边缘图来源、Sobel 来源、舍入方式），看峰值是否变化。四种组合都在 99–102，投票阶段排除。
6. 枚举低阈值结果：`votesThreshold=1` 时 CUDA 在 A 图上出 97 个圆，离真实圆心最近的偏移 2px。然后在这个圆心和真实圆心上分别算半径直方图，峰值 35 对 51。分叉点定位到半径估计。

第 6 步的直方图是整条证据链的关键：把两版差异收敛到一个可以手算的 5 元数组上，后面的结论都从这里推。

## CUDA 阈值怎么定

两版的半径估计对阈值的要求不同，CUDA 需要独立的阈值，这不是参数没调好。

阈值下界由「圆心偏移最大时单 bin 能攒多少票」决定。偏移最大时像素近似均匀摊到所有 bin，单 bin 峰值约等于 `像素数 / bin 数`。阈值要低于这个数才不漏检：

```
num_bins = maxRadius - minRadius + 1
cuda_votes_threshold ≈ 边缘像素数 / num_bins × 安全系数
```

边缘像素数可以用 CPU 版在同一条参数下的最大累加值估，安全系数取 0.8–0.95。本例 130 像素、5 个 bin，130 / 5 × 0.9 ≈ 23，实测阈值 25 时 A、B 两图都能检出真实圆心。

这个公式只给初始值。边缘像素数受打光、曝光、对焦影响，换型后要用现场图像标定。

降阈值的代价是虚警变多，靠下游过滤兜住：`minDist` 空间去重、ROI 限制、圆轮廓完整度过滤（见 [opencv-morphology-dilated-circle-completeness](practice-morphology-dilated-circle-completeness.md)）。本例阈值降到 25 后 A 图出 2 个候选、B 图出 3 个，完整度过滤能排除多余候选。

## 改 kernel 划不划算

把 CUDA kernel 改成细 bin 加滑动窗口，理论上能和 CPU 对齐。不做的原因：

- 要 fork 并维护 cudaimgproc 模块，Jetson 上换掉 NVIDIA 预编译的 OpenCV 需要整包重编。
- 直方图从 5 个 bin 涨到 20 个，共享内存占用翻四倍，block 并行度下降。
- 窗口每个 bin 要读 10 个邻居，共享内存访问次数增加。
- OpenCV 维护者在 #7830 的回复是这个方向的定论："GPU-based algorithms with 'bit-exact' results are usually very ineffective." 官方不会为对齐 CPU 改 kernel。

改一个配置参数就能解决的事，不值得动 kernel。

## OpenCV 本身不回退 `minDist`

`cv::HoughCircles` 要求 `minDist > 0`，传 0 直接抛 `StsOutOfRange`（`hough.cpp` 参数检查）。CUDA 版不检查，`minDist ≤ 1` 时跳过圆心去重。如果项目配置里写 `min_dist: 0` 却没有报错，是项目封装层做了回退（比如取 `min_radius`），不是 OpenCV 的行为。换型时看封装层代码确认回退值合不合理。

## 相关页面

- [opencv-cuda-parallel-access](practice-cuda-parallel-access.md)：多线程共享 GPU 的 Context 与 Stream 用法，其中 Hough 参数对照表的「语义一致」说法以本文为准。
- [opencv-morphology-dilated-circle-completeness](practice-morphology-dilated-circle-completeness.md)：圆轮廓完整度过滤，CUDA 降阈值后的虚警由它兜底。
- [00-roadmap](roadmap.md#Session 7: Hough 变换与几何检测)：Hough 变换的学习路线。
