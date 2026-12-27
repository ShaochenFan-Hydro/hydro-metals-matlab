# 浊度与实测悬沙估算河流铜浓度的跨年表现

美国克拉克福克河上游两站的配对检验与误差分解 · 研究稿 v2.0

[阅读论文 PDF](06_report/report.pdf) · [整包下载 ZIP](https://github.com/ShaochenFan-Hydro/hydro-metals-matlab/releases/download/v2.0.0/hydro-metals-matlab-v2.0.0.zip) · [可编辑正文](06_report/report_source.txt) · [图表与数据索引](11_study/README.md) · [MATLAB](08_matlab/README.md)

历史浊度公式用于后续水年时，误差最先出现在哪一步？我们用美国地质调查局（USGS）的水样和固定站记录，在相同采样时刻比较两种铜浓度模型，再用[原发表公式](https://pubs.usgs.gov/publication/sir20235021/full)追踪浊度、悬沙与全水样铜之间的估算偏差。

## 同一批水样上的结果

在 Deer Lodge 和 Garrison 分站拟合，2019–2020 水年合计 37 组训练样本。下表为 2022–2024 水年 21 个采样日的结果。2021 水年没有满足配对条件的同期浊度记录。

| 测试水年 | 水样数 | 浊度模型 MAE（µg/L） | 实测悬沙模型 MAE（µg/L） | 实测悬沙模型误差较小 |
| --- | ---: | ---: | ---: | ---: |
| 2022 | 11 | 16.02 | 5.68 | 6 |
| 2023 | 12 | 44.59 | 15.23 | 9 |
| 2024 | 12 | 6.83 | 3.23 | 9 |
| **合计** | **35** | **22.67** | **8.11** | **24** |

![实测全水样铜与两类模型的估计值，以及各站各水年的平均绝对误差](11_study/figures/fig1_pairs.png)

**每次采样的收益差别很大。** 按未舍入值计算，平均绝对误差（MAE）相差 14.55 µg/L，逐样差值中位数仅为 3.67 µg/L。2023 水年占三年累计误差净差的 69.2%。删去 2022 年 6 月 8–9 日一轮采样后，当年的误差排序反转。[配对结果及删年检验](11_study/inference/README.md)

**偏差在估算悬沙时已出现。** 用原发表公式检查 2023 年 4–6 月的 7 组样本，浊度估算的悬沙和铜均低于实测值。这一时段仅覆盖 4 个采样日。粒径和仪器对照仍无法确定物理成因，结果也不足以估算全年铜负荷误差。[逐项分解](11_study/results/transfer_summary.csv) · [细粒与仪器核查](11_study/diagnosis/README.md)

## 资料与复算

- [研究稿及离线 HTML](06_report/report.html)配有中英文摘要、3 幅图、5 张表和[12 条参考文献](11_study/evidence/README.md)。下载后可直接打开。
- [四站资料](10_pilot/sensors/README.md)含 276 组铜与悬沙观测。114 组用于后续水年流量对照，其中 35 组符合两站浊度主检验条件。另附[过程模型试验](10_pilot/README.md)，用于考察参数敏感性，未经河段实测率定。
- [结果索引](05_results/README.md)和[复查记录](07_audit/README.md)区分当前研究和[早期背景报告](06_report/background_v1/report.pdf)。旧筛选表仍用于重建历史样本。

先在项目根目录校验交付文件，再安装依赖并复算。参考环境为 Windows x64、Python 3.10。安装依赖后可离线运行。

~~~powershell
python -B 04_code/manifest.py
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -X utf8 11_study/run.py
~~~

默认从冻结的配对数据生成分析表、图片和 HTML。加 `--full` 可从归档资料重建配对及补充分析。加 `--pdf` 使用本机 Chrome、Chromium 或 Edge 打印论文。若需同时重做早期背景计算，可运行 `python -B -X utf8 04_code/run_all.py`。更换数据后需重新核读正文与断言。

在 MATLAB 中进入 `08_matlab` 后运行 `stats = start_here();` 即可查看样本和误差。此入口仅经静态检查。[第三方模型获取说明](08_matlab/RESTORE.md)列出另行下载和许可要求。FVCOM 主程序按[上游协议](https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/LICENSE.md)单独获取。

## 来源与使用范围

[美国水样和传感器来源](10_pilot/sensors/sources.json)及[历史资料](03_data/clark/README.md)保留原始出处。历史与年度全水样铜消解步骤的一致性尚待确认。背景资料中的香港数据来自香港特别行政区政府环境保护署、香港天文台、DATA.GOV.HK 及 CSDI，原权利归政府及相关机构。文献、数据与第三方代码遵循各自权利说明。
