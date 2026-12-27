# Upper Clark Fork 的离散样、水文记录与程序口径

本地抓取于 2026-12-27。每份原始文件的下载地址、尺寸和 SHA-256 见 [sources.json](sources.json)。数据来自美国地质调查局 USGS，经 WQP、NWIS、ScienceBase 或 USGS 出版平台获取。保留原始结果标记及修订声明。USGS 数据或报告中若含第三方材料，重新使用前应阅读对应说明。

## 按冻结快照复核

- raw/12323800.zip、12324200.zip、12324400.zip、12340500.zip 是 [Water Quality Portal](https://www.waterqualitydata.us/) 的历史结果 CSV 压缩包。按站点编号一次下载，包含本分析未采用的年份和项目，未把 2024 年以后的更新视为已收齐。新数据应核对 [WQX3 变化](https://waterdata.usgs.gov/blog/wqx3/) 和 [USGS 样本下载](https://waterdata.usgs.gov/download-samples)。
- raw/FY23_Clark_Fork_Water_Quality_Data.csv 及同名系列 Metadata.xml、usgs2023.json 对应 [King，2025，水年 2023](https://doi.org/10.5066/P136UWCT)。使用环境样 Environmental，保留 U 与 F 的异常次序，排除 Field Blank 和结果有 RC 标记者。CSV 行号从 1 开始含表头，ID 为 FY23_line_加行号。这一版字段为 filtered / unfiltered，不直接假设未过滤口径等同于历史全部消解方法。仅用此来源评价 2023 水年，防止 WQP 同期重复。
- raw/q.rdb 是 USGS 12324200 从 1992-01-01 至 2023-09-30 的日均流量。敏感性检查仅取 2016–2020 水年。A:e 是经审查且为估计值。raw/*_2019.rdb 是两站当地时钟 2019 年 4–6 月的 00060、63680 序列，使用完整的共同窗口，未用缺测插值。15 分钟值仅作为各自左端点的分段常数。旧 USGS 地址可能迁移，下载失败不影响离线复核。
- 参考文献可从原站获取，包括 [2017 监测报告](https://doi.org/10.3133/ofr20191060)、[2020 监测方法](https://doi.org/10.3133/ofr20221090)、[20 年综合分析](https://doi.org/10.3133/sir20235070)、[2019–20 代理研究](https://doi.org/10.3133/sir20235021)。末一项也以 L05 收录。正式引用请核对各版首页。历史项目并非所有年份都采用相同方法。

## 样本约定

|输出字段|原始来源|意义|
|---|---|---|
|site, id, date, time, zone|站号与采样活动 ID 或源文件行号|当地采样时间，未按日期拼凑不同活动|
|Q|00061 瞬时流量或专项 Discharge|m³/s。每 ft³/s 乘 0.028316846592|
|SSC|80154 或 Suspended_Sediment_Concentration|mg/L，不含 70331 等百分比数据|
|U, F|01042 与 01040，专项 Copper_wu 与 Copper_wf|µg/L，水样口径如报告第 12 页|
|diff_ugL, frac_proxy|U−F 与 (U−F)/U|诊断性差值及比例，负值留作质控，不当真实颗粒比例|
|Kd_app_Lkg|10⁶(U−F)/(SSC×F)|仅在 U＞F 时报告，不作为反应数据库的热力学常数|
|instant_g_s|0.001 × Q × U|瞬时质量速率，假定样品代表过水断面|
|wy, flow_code, source|水年、原始流量口径、来源|水年从上一年 10 月 1 日开始|

主表严格要求同一活动下四项配齐。WQP 只纳入 Water、Sample-Routine、Actual、Accepted，无检测或限定标记，量纲正确且数值为正。原始记录若同一活动同一参数重复，脚本中止复核。2018-06-06 Deer Lodge 滤液接近全水样，2023-07-12 Galen 滤液高于全水样，需追原报告与实验室质控。2019–20 年 Galen、Garrison 另将同样本的 00060 作为独立扩展集，写入 us_alt_00060.csv，由 flow_code 保留原始码值。不能据字段相近假定它与 00061 的时刻代表性完全一致。扩展集不用于训练或补主表缺失。

在工程根目录执行 `python -B 04_code/observations.py` 完成本地散列检查和实测主表计算。加 `--refresh-to 07_audit/fresh_usgs` 可尝试下载到另一目录，地址失效或动态生成压缩包哈希改变时保留原快照。更新后应重新核对版本、表头、质量标记与 ID，不能用下载时间替代样品时间。
