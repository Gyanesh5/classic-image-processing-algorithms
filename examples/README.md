# 示例代码约定

- 每个目录对应一张上游算法卡：`examples/<card-id>/`，如 `examples/03-03-gaussian-filtering/`
- 每个目录一个 `main.py`，**只依赖 `opencv-python-headless` + `numpy`**，用合成图或 `assets/` 下自带的小图，不读外部路径
- 脚本可直接运行：`uv run --with opencv-python-headless --with numpy python examples/<id>/main.py`
- 输出用 `print` 给数值，用 `assert` 自检算法性质（如滤波后均值不变、Otsu 阈值落在两类之间）；**不确定的结论不写进输出**
- 用到 CUDA 的示例放 `cuda/` 子目录，文件头 `import cv2; if not cv2.cuda.getCudaEnabledDeviceCount(): skip`
- 每个示例文件头注释：对应卡 id、本例验证卡的哪一条结论（引用卡的章节号）
