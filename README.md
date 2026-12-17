# Typhoon · 台风

**F6 · 同样生成三段，怎样知道是哪一步起了作用？**  
**F6 · What helps when each method generates three candidates?**

[F6 · 交互教材](https://representation-engineering.chris02.chatgpt.site/#F6) · [Git bundle · 两个教学版本](https://representation-engineering.chris02.chatgpt.site/labs/F6.bundle)

这里的 main 提供可运行的参考解。练习用的起点和答案标签都在 F6.bundle 中。打开一个空文件夹并运行以下命令。

The main branch holds the runnable solution. For both tagged versions, start in a fresh directory.

```bash
curl -fL https://representation-engineering.chris02.chatgpt.site/labs/F6.bundle -o F6.bundle
git clone F6.bundle typhoon-lab
cd typhoon-lab
```

## 在 VS Code 里开始 · Start in VS Code

用 VS Code 打开仓库文件夹，选择 Python 3.11 或更高版本，打开集成终端。两个脚本只用 Python 标准库。在干净的工作区里，从练习标签开一条分支。

Open the repository folder, select Python 3.11 or later and open the integrated terminal. Both scripts use the Python standard library. Start a practice branch from the exercise tag in a clean working tree.

```bash
git switch -c my-typhoon start
python -m unittest -v
```

在 `typhoon.py` 搜索两处 `TODO`。第一次运行会显示 `NotImplementedError`。完成第一个函数后，先运行 `python -m unittest -v test_typhoon.TyphoonTest.test_one_turn`。再完成第二处选择逻辑。

Find both `TODO` comments in `typhoon.py`. The first run raises `NotImplementedError`. After completing the first function, try `python -m unittest -v test_typhoon.TyphoonTest.test_one_turn`. Then implement the second selection rule.

```bash
python typhoon.py
python -m unittest -v
git diff solution -- typhoon.py
```

`main` 和 `solution` 提供参考实现。若直接阅读答案，在仓库根目录运行上面的两条 Python 命令。

The reference implementation is on `main` and tagged `solution`. To run it directly, use the two Python commands above from that checkout.

## 一轮的选择 · One turn

目标风级为 9，在十二级量表上为 0.75。先按标定均值选一个配置，再比较逐个生成之后按本轮探针选一段的结果。误差取分数与目标之差的绝对值。读者分数只用于事后评价。

The target is force 9 on a twelve-step scale, or 0.75. Static selection picks a configuration from its calibration mean and generates once. Adaptive selection generates once per configuration and keeps the closest current probe score. Measure absolute error against the target. Reveal the independent reader score after selection.

| 配置 / Config | 标定 / Calibration | 本轮探针 / Probe | 独立读者 / Reader |
| --- | ---: | ---: | ---: |
| A | 0.20 | 0.35 | 0.30 |
| B | 0.60 | 0.52 | 0.72 |
| C | 0.90 | 0.77 | 0.56 |

**TODO 1.** `nearest` 返回距离最小项的下标。分数存成整数百分位。60、90 离 75 都有 15，按出现顺序取前一项。  
**TODO 1.** Return the closest index from `nearest`. Scores are integer hundredths. Both 60 and 90 lie 15 from 75, so keep the earlier index.

## 相同预算下的对照 · Matched generation budgets

一个整数代表一个海况 token。候选中心是上一个入选海况的 40% 加上配置标定值的 60%，四舍五入。加上 −15 到 15 的均匀整数噪声生成海况，再分别加入 −8 到 8 和 −5 到 5 的独立噪声，得到探针和模拟读者的读数。每项读数都限制在 0 到 100。每轮入选的海况成为下一轮的前缀。

One integer represents a sea-state token. Round a mixture of 40% previous state and 60% configuration mean. Add discrete uniform noise from −15 to 15 to generate a candidate. The probe and simulated reader observe it with independent noise in [−8, 8] and [−5, 5]. Clip each result to [0, 100]. The chosen state feeds the next step.

每条路径从 25 开始，依次追踪风级 3、6、9、12、9、6、3。用种子 8 重复 128 次。四种方法共享相同轮次和候选序号的随机数。开销按实际生成的候选数计。

Each path starts at 25 and follows forces 3, 6, 9, 12, 9, 6, 3. Seed 8 produces 128 paths. The four methods share random draws at matching steps and candidate positions. Cost counts generated candidates.

| 方法 / Policy | 配置 / Configurations | 保留 / Keep |
| --- | --- | --- |
| `single` | 静态选一次 / static once | 第一项 / first |
| `three-first` | 静态配置重复三次 / static three times | 第一项 / first |
| `three-best` | 静态配置重复三次 / static three times | 探针最接近目标 / closest probe |
| `diverse-best` | A, B, C 各一次 / once each | 探针最接近目标 / closest probe |

**TODO 2.** 在 `choose` 中根据最后一列决定下标。比较后面三行的平均绝对误差（MAE）。先保持配置不变，只改变筛选。再保持筛选不变，只改变配置。  
**TODO 2.** Select the index in `choose` using the final column. Compare mean absolute error (MAE) across the last three rows. Change the selection rule with configurations fixed, then vary the configurations while keeping the selection rule fixed.

## 来源 · Source

静态与自适应选择的思路取自 Wei、Pham、Cayley 和 Pavlick 的 [Activation Steering the Nan-Shan in Typhoon](https://arxiv.org/abs/2611.17768) 第 4.3 节。表中数值、整数海况模型及预算对照均为本教材自编。

The static and adaptive selection rules draw on Section 4.3 of [Activation Steering the Nan-Shan in Typhoon](https://arxiv.org/abs/2611.17768) by Wei, Pham, Cayley and Pavlick. This textbook supplies the example scores, integer generator and budget controls.

## 核对结果 · Check your results

静态选择 B，探针误差 0.23，读者误差 0.03，生成一次。按探针选择 C，误差分别是 0.02 和 0.19，生成三次。两个评分者对改进方向的判断相反。

Static selection picks B in one generation, with errors 0.23 and 0.03. Probe selection picks C after three generations, with errors 0.02 and 0.19. The two evaluators disagree on which output improved.

| Policy | Probe MAE | Reader MAE | Candidates |
| --- | ---: | ---: | ---: |
| `single` | 0.1501 | 0.1489 | 896 |
| `three-first` | 0.1501 | 0.1489 | 2688 |
| `three-best` | 0.0667 | 0.0862 | 2688 |
| `diverse-best` | 0.0918 | 0.0975 | 2688 |

只增加两次生成并保留第一项，路径完全相同。对三次抽样复选，读者 MAE 降低 0.0626。改用三种配置，读者 MAE 增加 0.0113。差值用未舍入的数计算。把生成噪声改成零，再运行一次，哪两行会重合？

Generating two extra samples and retaining the first yields identical paths. Ranking the repeats reduces reader MAE by 0.0626. Diversifying configurations then increases it by 0.0113. Differences use unrounded values. Set generation noise to zero, rerun the experiment and inspect the roles of probe and reader noise.
