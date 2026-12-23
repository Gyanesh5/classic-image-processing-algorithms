---
title: OpenCV CUDA 多程序并行访问
source_vault: NoteZone/concepts/opencv-cuda-parallel-access.md
source_mtime: 2026-12-19T13:05
tags: [opencv, cuda, GPU]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-cuda-parallel-access.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

> [^extracted]: 基于 3 轮深度讨论的实践经验（05-30 → 06-01）

## 核心问题

多程序/多线程同时调用 `cv::cuda::` 接口访问 GPU，会遇到 CUDA Primary Context 限制。

---

## 1. 多线程（同一进程内）✅ 基本可行

多个线程可以共享同一个 CUDA Context，各自创建 `cv::cuda::Stream` 来异步执行：

```cpp
cv::cuda::Stream stream1, stream2;

// 线程1
cv::cuda::resize(src1, dst1, size, 0, 0, INTER_LINEAR, stream1);

// 线程2（同时运行）
cv::cuda::resize(src2, dst2, size, 0, 0, INTER_LINEAR, stream2);

// 等待完成
stream1.waitForCompletion();
stream2.waitForCompletion();
```

**关键**：不同线程用不同的 Stream，避免互相阻塞。

---

## 2. 多进程（独立子程序）⚠️ 需要注意

### CUDA 默认限制

- **同一 GPU 上，同一时刻只有一个进程能创建 CUDA Primary Context**
- 启动多个独立进程都尝试调用 `cv::cuda::`，第二个进程会报 `CUDA_ERROR_PRIMARY_CONTEXT_ACTIVE`

### 解决方案

| 方案 | 原理 | 限制 |
|------|------|------|
| **MPS (Multi-Process Service)** | 让多个进程共享同一个 GPU context | 仅限 Linux，仅限 Tesla/专业卡（RTX 不支持） |
| **多 GPU** | 每个子程序绑不同的 GPU | 需要 2 张卡 |
| **单进程多线程** | 用 `std::thread` 或 Python `threading` 推荐方案 | 同进程内共享 context |

---

## 3. 单进程 + 多 Stream 流水线设计

**最实用的双图并行处理方案：单进程 + 两个 CUDA Stream，让 YOLO 和圆检测的计算交错执行。**

### 架构设计

```
GPU Timeline (单卡并行)

Stream 1:  ── Upload1 ── YOLO1 ── Circle1 ── Download1 ──
Stream 2:        ── Upload2 ── YOLO2 ── Circle2 ── Download2 ──
                  ↑ 交错执行，最大化 GPU 利用率
```

### 为什么用流水线而不是简单并行

单纯"两张图各自跑完"是 **宽度并行**，但 YOLO 和圆检测用的是 GPU 不同计算单元（Tensor Core vs CUDA Core），流水线可以让它们**真正重叠执行**：

```
时间轴（宽度并行 vs 流水线）：

宽度并行：
Stream A:  [====YOLO====][===Circle===]
Stream B:                        [====YOLO====][===Circle===]
                                        总时间 = 2x单张

流水线（交错）：
Stream A:  [====YOLO====][===Circle===]
Stream B:            [====YOLO====][===Circle===]
                                    总时间 ≈ 1.3x单张
```

### Python 实现方案

```python
import cv2
import numpy as np
import threading
from queue import Queue

# 初始化（只做一次，避免重复创建 context）
model = torch.hub.load('ultralytics/yolov5', 'custom', path='yolov5s.pt')
hough_params = cv2.cuda.createHoughCirclesDetector(
    dp=1.0, minDist=20, cannyThreshold=100, votesThreshold=50,
    minRadius=5, maxRadius=50, maxCircles=10
)

def process_stream(img, result_queue, stream_id):
    """在指定 Stream 上处理单张图片"""
    stream = cv2.cuda.Stream()
    
    # 上传到 GPU
    gpu_img = cv2.cuda_GpuMat()
    gpu_img.upload(img, stream)
    
    # YOLO 推理
    results = model(gpu_img, stream=stream)
    
    # 霍夫圆检测
    circles = hough_params.detect(gpu_img, stream=stream)
    
    # 下载到 CPU
    results = [r.download(stream=stream) for r in results]
    circles = circles.download(stream=stream)
    
    # 通知主线程
    result_queue.put((stream_id, results, circles))

# 主线程：调度双 Stream
img1 = cv2.imread('frame1.jpg')
img2 = cv2.imread('frame2.jpg')
results = Queue()

t1 = threading.Thread(target=process_stream, args=(img1, results, 1))
t2 = threading.Thread(target=process_stream, args=(img2, results, 2))

t1.start()
t2.start()
t1.join()
t2.join()

# 合并结果
while not results.empty():
    sid, yolo_res, circles = results.get()
    print(f"Stream {sid}: YOLO={yolo_res}, Circles={circles}")
```

---

## 4. CUDA 与 CPU 版本的参数差异

Hough 圆检测的 CUDA 版本参数名不同，`param2` 与 `votesThreshold` 的语义也不同：CUDA 在半径估计阶段用单 bin 计数过这个阈值，CPU 用滑动窗口累加值过，同一数值下 CUDA 更容易漏检。参数对照与根因见 [opencv-cuda-houghcircles-cpu-mismatch](practice-cuda-houghcircles-cpu-mismatch.md)。

CUDA 版不支持 `method` 参数，实现的是 `HOUGH_GRADIENT` 的简化版。

---

## 最佳实践

1. **单进程多线程** → 推荐（避免 Primary Context 冲突）
2. **每个线程一个 Stream** → 避免互相阻塞
3. **流水线设计** → 充分利用 GPU 不同计算单元
4. **初始化只做一次** → 避免重复创建 CUDA Context
5. **多进程场景** → 如果必须用，考虑 MPS 或多 GPU

---

## 相关资源

- OpenCV CUDA 文档：https://docs.opencv.org/4.x/db/d30/classcv_1_1cuda_1_1Stream.html
- NVIDIA MPS：https://docs.nvidia.com/deploy/pdf/CUDA_Multi_Process_Service_Overview.pdf