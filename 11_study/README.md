# 历史浊度关系在后续水年仍适用吗？

[研究稿](../06_report/report.html) · [原始资料与配对规则](../10_pilot/sensors/README.md) · [文献及用途](evidence/README.md) · [计算检查](checks.json)

对 Deer Lodge 和 Garrison 分站拟合。2019–2020 水年共 37 组训练样本，2021 水年没有有效的同期浊度，2022–2024 水年共 35 组测试样本。主结果以实测全水样铜为参照。同一天两站可能同时采样，因此 35 对误差只覆盖 21 个日期。

## 从图表回到观测

| 正文 | 数据与代码 | 读表要点 |
| --- | --- | --- |
| 表 1 | [配对覆盖率](inference/coverage.csv) · [配对总表](../10_pilot/sensors/paired.csv) | 保留缺配记录以检查入选偏差。 |
| 表 2、表 4、图 2 | [原公式和逐样分解](transfer.py) · [逐样值](results/transfer_rows.csv) · [分组统计](results/transfer_summary.csv) | 依照 [USGS 报告表 7–9](https://pubs.usgs.gov/publication/sir20235021/full)固定系数，含原回变换校正。 |
| 表 3、图 1 | [成对误差](inference/paired_errors.csv) · [汇总](inference/summary.csv) · [采样轮次与删年分析](inference/README.md) | 主结果取 refit，在同一批训练样本上拟合，测试期模型固定。 |
| 图 3、现场读数对照 | [粒径及两种仪器的核查](diagnosis/README.md) · [逐样读数](diagnosis/instruments.csv) | 粒径比较含训练期与测试期，仪器替换只用测试期内两种读数齐全的 22 组。 |
| 表 5 | [四站对照](results/four_sites.csv) · [建模](../10_pilot/sensors/compare.py) | 比较仅流量与流量加实测悬沙。全水样和过滤铜是相同样本的两个指标，不能合计样本数。 |
| 讨论 | [更新训练期与分段剔除](results/robustness.csv) · [剔除采样轮次或水年](inference/deletions.csv) · [权重](inference/balance.csv) | range 只按各变量的单独范围筛选。2023 年 4–6 月的窗口属于事后诊断。 |

## 如何读误差分解

在 [逐样表](results/transfer_rows.csv) 中，U 为全水样铜观测值，单位为 µg/L。T 为固定仪器浊度，单位为 FNU。SSC 为实测悬沙，单位为 mg/L。S_hat 为浊度估算的悬沙。p_T 和 p_SSC 是共同样本重新拟合后的预测，rolling_T 和 rolling_SSC 仅使用测试水年之前的数据逐年更新模型。

原发表公式得到三列铜估值。direct 用浊度直接估铜，chain 将浊度估算的悬沙代入悬沙估铜式，measured 将实测悬沙代入同一个公式。逐行满足下式。

~~~text
ln(direct / U) = direct_offset + proxy_shift + residual
direct_offset  = ln(direct / chain)
proxy_shift    = ln(chain / measured)
residual       = ln(measured / U)
~~~

三项可正可负，取绝对值后一般不满足加和关系。分解能定位估计偏差出现在哪一步，不能据此确定粒径、污染来源或传感器的因果贡献。

## 离线复算

在项目根目录按[环境说明](../README.md)安装依赖。用 `python -B -X utf8 11_study/run.py` 校验输入、复算本目录 14 张 CSV、重画[三幅图](figures/)并生成自包含 HTML。用 `--full` 从随附的资料重建补充分析和传感器配对。需要 PDF 时加 `--pdf`。正文中的数值与解释由作者编写，输入改变后须重新核读，脚本只对关键结果设有数值断言。
