# Embodied HL 15：十五项 RGB 机械操作

[English](README.md) · [复现协议](docs/PROTOCOL.md) · [完整数据](data/) · [第三方归属](THIRD_PARTY.md)

![15项任务真实本地仿真动态回放](media/robotics-15-real.gif)

**真实仿真回放（3×5 网格）**：第一行为五项 INTACT-Zero 启发的 MyJEPA 场景，后两行为十项 MetaWorld 原生任务。此为独立于定量测试的代表性开发回放。[查看或下载 2560×1600、15 秒完整 MP4](media/robotics-15-real.mp4) · [高清静帧](media/robotics-15-poster.jpg)。

## 实测结果

| 独立基准 | RGB 启发式策略 | 均匀随机 | 零动作 |
|---|---:|---:|---:|
| MyJEPA 原始五项 | **24,980/25,000（99.92%）** | — | — |
| MetaWorld 十项 | **4,984/5,000（99.68%）** | **1/5,000（0.02%）** | **0/5,000（0.00%）** |

原版五项的成功计数均与原作者报告一致。新增十项在每项 500 个全新留出起点、完整原生 500 步时限、相同官方成功判定下评测，八项 500/500；Basketball 491/500，StickPull 493/500。两组不同成功定义和分母不合并。

[逐任务详细结果与外部基准](docs/QUALITY.zh-CN.md) · [CSV](data/quality-external.csv) · [JSON](data/quality-external.json)

篮球进圈后会自然掉落，因此回合成功和最后一步成功分开；StickPull 的少数高 x 目标接近原生滑轨及三维容差限制。未修改物理、评分器或成功阈值。

## 系统吞吐

相同策略、同 320 个流式起点、每个完整 500 步：冷串行 **4.83 成功回合/秒**，十工人并行复用渲染上下文 **57.06 回合/秒（11.82×）**，三次测量取中位数。两者均 286/320 成功，动作完全一致。并行评测吞吐不等同于单个机械臂执行速度或成功率倍数增长。

## 运行

当前可运行的基准参考实现包括完整 15 项整合、依赖适配、冻结策略和吞吐测试；上面的更新质量数据单独列出。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-envpool-lock.txt
.venv/bin/python suite.py stream
.venv/bin/python suite.py eval --split dev --n 1 --workers 1 --tag smoke
python3 suite.py verify
```

[原版五项安装与评测](docs/ORIGINAL.md)使用独立依赖环境、固定上游提交及 macOS 兼容适配，不打包上游代码、模型资产或原作者视频。此私有仓库中的仿真镜头为本地实际运行生成。

运行中的策略仅接收任务名、RGB 和自己的动作历史；相机标定、物理几何、颜色先验及任务专用运动明确写入代码。开发集用于改进代码，独立测试不回调。无训练示范、神经网络、梯度训练或运行时大模型。不同版本、视角、时限的已发表神经策略仅作历史背景，不作头对头结论。
