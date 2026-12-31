# Embodied HL 15：15 项 RGB 具身控制

**基于可执行规则的 Heuristic Learning**：五项 INTACT-Zero 启发的工作台场景与十项原生 MetaWorld 机械操作。

[English](README.md) · [复现协议](docs/PROTOCOL.md) · [完整数据](data/) · [第三方归属](THIRD_PARTY.md)

![15项任务真实本地仿真动态回放](media/robotics-15-real.gif)

**真实仿真回放（3×5 网格）**：前五项为最新独立测试预定的首个 RGB 工作台场景起点；另九项为最新原生 MetaWorld 默认策略的首个起点。篮球画格明确标记为单独末步同步投篮实验的首个起点，不计入默认 4,994/5,000 汇总。所有画格动作摘要及实际评测结果与冻结记录完全一致，无按表现挑选。[查看或下载 1600×1000、15 秒完整 MP4](media/robotics-15-real.mp4) · [高清静帧](media/robotics-15-poster.jpg) · [逐任务回放验证](media/demo-provenance.json)。

## 实测结果

| 独立基准 | RGB 启发式策略 | 均匀随机 | 零动作 |
|---|---:|---:|---:|
| INTACT-Zero 启发的五项 RGB 工作台任务 | **25,000/25,000（100%）** | — | — |
| MetaWorld 十项 | **4,994/5,000（99.88%）** | **1/5,000（0.02%）** | **0/5,000（0.00%）** |

五项分别为 JEPA 字母排列、双臂魔方单面旋转 +90°、直立记号笔插入、耳机装入并关闭盒盖、两次外部推动后的 JEPA 字母追踪；五项各 5,000/5,000；同一批全新 25,000 起点固定外部参考策略为 24,985/25,000（99.94%），15 个失败全部修复、零配对退化。[五项详细配对评测](docs/ORIGINAL-QUALITY.zh-CN.md)。有限样本的 100% 不保证任意起点都成功。新增十项在每项 500 个全新留出起点、完整原生 500 步时限、相同官方成功判定下评测，九项 500/500；Basketball 500/500，StickPull 494/500。两组不同成功定义和分母不合并。

[逐任务详细结果与外部基准](docs/QUALITY-LATEST.zh-CN.md) · [CSV](data/latest-quality-external.csv) · [JSON](data/latest-quality-external.json)

篮球进圈后会自然掉落，因此回合成功和最后一步成功分开；StickPull 的少数高 x 目标接近原生滑轨及三维容差限制。未修改物理、评分器或成功阈值。

## Basketball 可选末步同步投篮

另取 **500 个全新配对起点**、同原生 500 步时限和评分，末步同步物理释放实现 **500/500 回合成功、500/500（100%）末步成功**；普通投篮同样 500/500 回合成功，末步 0/500。真实第 489 步开爪，夹爪上移撤离，球自然下降，通过目标，500 回合均满足侧视 RGB 分离代理指标。观测到末步前连续 4–5 步开爪成功，结果依赖释放时机，不能推断无底篮圈中的长期稳定保持。默认十项 99.88% 策略保持原样。

![真实开爪物理投篮与末步通过篮圈](media/basketball-terminal-demo.gif)

[查看 5.65 秒真实回放](media/basketball-terminal-demo.mp4) · [回放验证记录](data/basketball-terminal/demo-evidence.json) · [末步策略与真实配对结果](docs/BASKETBALL-TERMINAL.zh-CN.md) · [原始数据](data/basketball-terminal/) · 可选命令 `embodied-hl basketball-terminal --split dev --n 1 --tag terminal-smoke`。

## 优化历史

![实际评测日志生成的优化历史动态曲线](media/optimization-history.gif)

[查看完整 30 秒优化历史 MP4](media/optimization-history.mp4)。按同一批起点绘制真实开发反馈与首次成功步数曲线；不同评测样本单独展示，不将开发集或不同批次拼接成同协议结果。

## 系统吞吐

相同策略、同 320 个流式起点、每个完整 500 步：冷串行 **4.83 成功回合/秒**，十工人并行复用渲染上下文 **57.06 回合/秒（11.82×）**，三次测量取中位数。两者均 286/320 成功，动作完全一致。并行评测吞吐不等同于单个机械臂执行速度或成功率倍数增长。

## 运行

默认 CLI 执行最新已验证、冻结的 **99.88% RGB 启发式策略**。此前的吞吐参考实现与完整审计证据保留。运行文件和评测日志存于可写工作目录，避免写入安装目录。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-envpool-lock.txt
.venv/bin/python -m pip install --no-deps -e .
.venv/bin/embodied-hl verify
.venv/bin/embodied-hl list
.venv/bin/embodied-hl eval --split dev --n 1 --workers 1 --tag smoke
.venv/bin/embodied-hl eval --split test --tag quality-study --workers 4
.venv/bin/embodied-hl stream
```

通过命令前缀 `--workdir ./my-experiment` 指定可写工作目录。[完整运行与模块结构](docs/PACKAGE.md) · [五项工作台任务安装与评测](docs/ORIGINAL.md)（独立依赖环境、固定上游提交及 macOS 兼容适配，不打包上游代码、模型资产或原作者视频）。改进的五项工作台实验发布精确数值证据及冻结源码摘要，不分发修改后的外部策略文件；[本地确定性适配工具](docs/LOCAL_OVERLAY.md)可从用户授权的固定源码生成精确策略文件，原生后端依赖独立。仓库中的仿真镜头为本地实际运行生成。

运行中的策略仅接收任务名、RGB 和自己的动作历史；相机标定、物理几何、颜色先验及任务专用运动明确写入代码。开发集用于改进代码，独立测试不回调。无训练示范、神经网络、梯度训练或运行时大模型。不同版本、视角、时限的已发表神经策略仅作历史背景，不作头对头结论。

## 相关项目

- [INTACT-Zero](https://roboparty.github.io/INTACT-Zero/)：前五项 RGB 工作台场景的启发来源。
- [HaochenZhao/myjepa](https://github.com/HaochenZhao/myjepa)：五项 RGB 工作台场景；原始公开结果 24,980/25,000。
- [EnvPool](https://github.com/sail-sg/envpool) 与 [Meta-World](https://github.com/Farama-Foundation/Metaworld)：十项原生机械操作仿真。
- [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/)：Heuristic Learning 方法论。
