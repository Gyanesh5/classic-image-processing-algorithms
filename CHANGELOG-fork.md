# fork 变更清单

格式：日期 · 分支 · 变更 · 验证方式

## 2026-12-23 · feat/learning-notes-and-examples

**迁入学习笔记** `notes/`（14 页，来自个人知识库 NoteZone）

- `session-1-image-io` ~ `session-6-feature-detection`：OpenCV 课程 6 节笔记
- `practice-morphology-dilated-circle-completeness`：形态学膨胀优化圆轮廓完整度（含性能对比）
- `practice-cuda-houghcircles-cpu-mismatch`：CUDA HoughCircles 与 CPU 结果不一致的根因分析
- `practice-cuda-parallel-access`：OpenCV CUDA 多程序并行访问
- `practice-cjk-text-rendering`：OpenCV 中文标注渲染方案与性能实测
- `roadmap` / `cheatsheet` / `ladder` / `resources`：课程路线图、速查表、能力阶梯、资源清单
- 转换：去 frontmatter、wikilink → 相对 Markdown 链接（14 页 0 残留、0 断链）；留在知识库的页改为纯文本
- 验证：`migrate_opencv_notes.py` 输出 `TOTAL unresolved wikilinks: 0`；相对链接目标存在性检查 0 broken

**新增可运行示例** `examples/`（6 个，全部通过）

| 示例 | 对应卡 | 验证项数 | 结果 |
|---|---|---|---|
| `13-01-otsu-thresholding` | Otsu | 4（含手写 vs cv2） | 通过 |
| `05-13-hough-circle-ellipse-transform` | Hough 圆 | 4（含手写累加器） | 通过 |
| `03-03-gaussian-filtering` | 高斯 / 可分离卷积 | 4（含耗时对比） | 通过 |
| `05-07-canny-edge-detection` | Canny | 3（含 NMS 单像素宽统计） | 通过 |
| `12-02-opening-and-closing` | 形态学开闭 | 4（对偶、幂等、SE 尺寸） | 通过 |
| `05-17-harris-corner-detector` | Harris | 4（含手写 R 与 cv2 对比） | 通过 |

- 环境：OpenCV 4.14.0（opencv-python-headless）、numpy 2.5.5、`uv run --with`
- 验证：6/6 exit 0，输出存各自 `output.txt`

**新增** `ERRATA.md`：14 条核对记录（11 已验证、3 建议补充、0 建议更正）

**README** 顶部加 fork 说明块，上游正文未改

**未做**（下一步）：`_attachments` 中与迁出页相关的图未迁（本次 14 页均无 `![[...]]` 嵌入，无需迁）；ERRATA「待核对」4 条待写示例
