# Clark Fork 的浊度、悬沙与铜

**建议把首要检验定为同一站点、后续水年、同一批铜样上的误差比较。** USGS 已经发表当地的浊度与悬沙回归。用后续实测值判断哪项测量更有用，进一步检查结论是否由少数高浓度样本主导，能补充原研究。以下为针对性证据复核，未做系统综述。

## USGS 已经验证了什么

[Ellison、Sando 和 Cleasby（2023）全文](https://pubs.usgs.gov/publication/sir20235021/full)及[USGS 原版 PDF](https://pubs.usgs.gov/sir/2023/5021/sir20235021.pdf)的采样方法、模型校准、表 7–9 和表 11–12 给出以下依据。

- 2019–20 水年在 Deer Lodge（12324200）和 Garrison（12324400）加密采样，侧重中高流量。河道多个位置的垂向积分样按流量加权，浊度仪每 15 分钟记录单点信号。两者的空间代表性不同。
- 报告用逐步回归和删除残差预测误差平方和（PRESS）等方法选模。做过模型误差诊断，当时的拟合指标仍不足以判断后续水年精度。表 8 和表 9 有效样本数不同，直接比较两表的 R² 无法判定哪种传感器更好。
- 表 7 是从浊度等估算悬沙。表 8 直接用实验室悬沙估计铜。表 9 前两组用浊度直接估计铜，后两组用声学信号。下表摘录各铜模型的参数，按原公式 `U = exp(b0) × X^b1 × BCF` 计算全水样可回收铜（µg/L）。BCF 为回变换偏差校正因子。

|原表|站点|输入 X|b0|b1|BCF|样本数|R²|NSE|
|---|---|---|---:|---:|---:|---:|---:|---:|
|8|Deer Lodge|SSC，mg/L|1.277|0.764|1.035|22|0.94|0.78|
|8|Garrison|SSC，mg/L|1.111|0.816|1.013|23|0.98|0.98|
|9|Deer Lodge|浊度，FNU|1.877|0.810|1.062|24|0.89|0.76|
|9|Garrison|浊度，FNU|1.039|1.030|1.013|22|0.97|0.96|

原报告比较了多种负荷估算法，部分缺测浊度经过插值或跨站推算，详见 Estimated Turbidity Values 节。2019 年 Deer Lodge 的 5 月 20–21 日、Garrison 的 4 月 24–29 日均有删值记录。[同期样本](https://www.sciencebase.gov/catalog/item/64879df5d34ef77fcafe1cd1)可用于复核采样，[逐日铜浓度与负荷](https://www.sciencebase.gov/catalog/item/64879c80d34ef77fcafe1cca)是计算结果，不能作为验证浊度模型的独立观测。

## 流量和时间应该怎样对齐

核查[本地四站 WQP 原始档案](../../03_data/clark/README.md)中 2016–22 水年的全部流量记录，筛选前 96 条 00060 均标注 `StatisticalBaseCode=Mean`、`ResultTimeBasisText=1 Day`，152 条 00061 均标注瞬时流量。对应的 30208、30209 是换单位的计算结果，不能重复计数。参见 [WQP 参数字典](https://waterqualitydata.us/public_srsnames/)和 [NWIS 水质系统手册 §5.21](https://pubs.usgs.gov/of/2013/1054/pdf/OFR2013-1054_NWIS_ver5.pdf#page=771)。Deer Lodge 两条 WQP 00060 与同日站点均值略有差异，见[逐日对照](../observations/deer_lodge_daily.csv)。字段标签本身无法解释数值差异。

在 [USGS 瞬时序列服务](https://nwis.waterservices.usgs.gov/docs/instantaneous-values/instantaneous-values-details/)中，00060 也用于逐时刻流量。保留来源、站点、时区、记录时刻、质量标志和时间差。优先对齐采样时刻附近的有效原始值，另用仅限采样前的观测检验敏感性。冰期拆仪、污损和洪水失测会改变能进入比较的样本构成，需同时报告未匹配数量。最近邻配对不能消除断面积分采样与单点读数之间的差异。

后续年度资料可逐年回查 [2021](https://doi.org/10.5066/P92DSUHW)、[2022](https://doi.org/10.5066/P1IHH2D5)、[2023](https://www.usgs.gov/data/water-quality-data-clark-fork-and-tributaries-upper-clark-fork-basin-montana-october-2022) 和 [2024](https://www.usgs.gov/data/water-quality-data-clark-fork-and-tributaries-upper-clark-fork-basin-montana-october-2023) 水年数据。2024 水年覆盖 22 站。年度发布与 WQP 可能收录同一活动，不能相加。2023 年[元数据](../../03_data/clark/raw/FY23_Clark_Fork_Metadata.xml)允许多种采样方法，对未过滤铜消解步骤的说明不足以确认与历史 PLM77 完全等价，建议分年展示。

## 2017–18 年实测颗粒铜能说明什么

[Hornberger 和 Short（2022）](https://doi.org/10.5066/P9C9549V)提供同河 10 站实测颗粒铜。按[现场方法](https://data.usgs.gov/datacatalog/metadata/USGS.61f05417d34e8b818adc32d5.xml)和[站点表](../partition/Table_1_Site_Parameters.csv)，研究者在浅滩近底用 200 µm 网收集约一小时，每站布放三个采集器。水样在采集器上游取样并混合，过滤与未过滤各分三份。应聚合到站点和采样日期，三份水样不能作为三场独立事件。

|站点|颗粒采样日期|距[旧主表](../../05_results/us_pairs.csv)最近一次同站铜样|
|---|---|---|
|Galen|2017-08-08，2018-08-03|7 天，11 天|
|Deer Lodge|2017-08-06|9 天|
|Garrison，按坐标暂配|2017-08-08，2018-08-04|7 天，10 天|
|Missoula|2017-08-04|12 天|

**Garrison 有站号冲突。** 表 1 所列 12324590 由 USGS 登记为 [Little Blackfoot 支流](https://waterdata.usgs.gov/monitoring-location/USGS-12324590/)。表中名称及坐标 46.510911°N、112.789686°W 对应 [Clark Fork 干流 12324400](https://waterdata.usgs.gov/monitoring-location/USGS-12324400)。应保留原号，将坐标匹配列作候选。即使接受这个候选，也没有同日配对。

颗粒网只截留部分悬浮物，水样过滤孔径为 0.45 µm。两种处理覆盖的粒径范围差异很大。若[表 2](../partition/Table_2_Seston.csv)颗粒干重浓度为 µg/L，颗粒含铜量为 µg/g，两者乘积再乘 10⁻⁶ 才是截留部分折算的 µg Cu/L。该结果可检验粗颗粒贡献的量级，无法据此要求全水样与滤液之差闭合，更无法单独反演平衡分配系数。

## 区分假设的关键对照

1. **颗粒携铜。** 比较加入 SSC 后全水样铜与过滤铜各自相对基准的误差降幅。若两者均同幅度改善，应优先排查共同水源和季节变化。若仅全水样受益，再按粒级和有机质含量检验，仍不据此判定吸附速率。
2. **浊度代理失效。** 在同一批同时有 Q、浊度、SSC、铜的样本上，分别检查浊度到 SSC 和 SSC 到铜的误差。前段异常时排查传感器、粒径和断面代表性，后段异常时排查颗粒含铜量和滤液背景变化。两段直接回归的误差不能简单相加。
3. **洪峰来源。** 即便浊度峰早于流量峰，也可能源自近岸输入、支流汇入或局部床沙再悬浮。要区分这些机制，仍需按水流传播时间配对上下游，量化支流输入并观测床沙。当前离散铜样只支持检验采样时刻的浓度。
