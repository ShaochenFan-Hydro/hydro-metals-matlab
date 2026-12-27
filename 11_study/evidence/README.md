# Clark Fork 铜浓度估算的文献核验表

**研究问题。** 在 Deer Lodge 和 Garrison，把 以 2019–20 水年资料建立的经验式固定下来，用 2022–24 水年相同站点、相同采样时刻的铜样检验。比较直接输入浊度与输入实测悬沙浓度的误差，再检查浊度换算悬沙这一步的偏差。

下列 12 项来源包括 4 项 USGS 报告或数据发布和 8 篇同行评议原始研究。表中年份指发表或发布年份。文献中的总悬浮固体（TSS）、悬沙浓度（SSC）、现场浊度和固定仪器浊度保留原测量定义。

## 直接依据

|来源和核对位置|可支撑的论断|证据边界|
|---|---|---|
|E01 · Ellison, Sando & Cleasby（2023）[USGS SIR 2023–5021](https://pubs.usgs.gov/publication/sir20235021/full)，[DOI](https://doi.org/10.3133/sir20235021)。采样、缺测处理、回归分析、表 7–9|两站用 15 分钟固定仪器记录与离散样本建立回归。原报告用删除残差预测误差平方和（PRESS）等指标选模。表 7 为浊度估算 SSC，表 8 为 SSC 估算金属，表 9 前两组为浊度估算金属。|报告做过模型诊断。不同公式的校准样本数也有差别，不能按表内 R² 直接判断后续水年优劣。|
|E02 · Ellison（2023）[Grant-Kohrs 两站 2019–20 水年数据](https://doi.org/10.5066/P9330BXM)。[现场样本](https://www.sciencebase.gov/catalog/item/64879df5d34ef77fcafe1cd1)及[逐日估算](https://www.sciencebase.gov/catalog/item/64879c80d34ef77fcafe1cca)|同一发布下可区分采样测定和模型推算。离散样本可按站号与时刻交叉核对。|与 E01 共用研究资料。逐日铜序列使用模型计算，不能充当独立的验证观测。|
|E03 · King（2025）[Clark Fork 2023 水年](https://doi.org/10.5066/P136UWCT)，[USGS 发布页](https://www.usgs.gov/data/water-quality-data-clark-fork-and-tributaries-upper-clark-fork-basin-montana-october-2022)。CSV 和 XML 字段说明|21 站年度资料将过滤铜、未过滤铜、现场多参数仪浊度（FNU）和实验室浊度（NTRU）分别记录。|现场读数与固定仪器即便同为 FNU，也需核对空间与时刻。未过滤铜的标签不足以证明与历史可回收铜消解方法完全一致。|
|E04 · King（2026）[Clark Fork 2024 水年](https://doi.org/10.5066/P13G4VJY)，[USGS 发布页](https://www.usgs.gov/data/water-quality-data-clark-fork-and-tributaries-upper-clark-fork-basin-montana-october-2023)。CSV 和 XML 方法说明|原表中环境样有 173 行、22 个站号，与发布页及元数据摘要的站点数相符。可检验此前发表公式在另一个水年的误差。|XML 方法段仍写 21 站。这里按原表唯一站号计数，173 行是全网环境样数量，不能当作两站留出样本数。|

## 同行评议研究

|来源|可支撑的论断|证据边界|
|---|---|---|
|E05 · Nasrabadi 等（2016）[Using total suspended solids (TSS) and turbidity as proxies for evaluation of metal transport in river water](https://doi.org/10.1016/j.apgeochem.2016.03.003)，*Applied Geochemistry* 68，1–9|伊朗 Haraz 河 10 个点、两季、含铜的 8 种元素。在观测范围内，TSS 与浊度都能用于估计金属浓度。|其 TSS 为 202–1212 mg/L，浊度为 63–501 NTU。不能把该结果外推至低悬沙环境，或直接对比 TSS 与 SSC、NTU 与 FNU 的校准系数。|
|E06 · Landers & Sturm（2013）[Hysteresis in suspended sediment to turbidity relations due to changing particle size distributions](https://doi.org/10.1002/wrcr.20394)，*Water Resources Research* 49，5487–5500|美国佐治亚州 Yellow River 的 5 场事件、195 组同步测量显示，细颗粒粒径分布变化可伴随 SSC 与浊度关系的滞回。|研究关注粒径小于 16 µm 的部分。仅凭小于约 63 µm 的质量百分数，无法还原这一粒级内的分布或确认本站偏差的原因。|
|E07 · Rymszewicz 等（2017）[Measurement differences between turbidity instruments, and their implications for suspended sediment concentration and load calculations: A sensor inter-comparison study](https://doi.org/10.1016/j.jenvman.2017.05.017)，*Journal of Environmental Management* 199，99–108|野外比较的四台设备可以各自建立良好的浊度与 SSC 关系，同一 SSC 对应的浊度读数仍可能不同。|说明应核实仪器和校准记录，不能据此认定两站换机、漂移或损坏。|
|E08 · Stutter 等（2017）[Evaluating the use of in-situ turbidity measurements to quantify fluvial sediment and phosphorus concentrations and fluxes in agricultural streams](https://doi.org/10.1016/j.scitotenv.2017.07.013)，*Science of the Total Environment* 607–608，391–402|相邻的两个农业流域虽有相似土壤和土地覆盖，涨水期悬浮物与浊度回归的斜率和截距仍有差异。|研究检验跨流域校准，不能将其直接作为 Clark Fork 同一站点跨年变化的证明。|
|E09 · Horowitz 等（1996）[The effect of membrane filtration on dissolved trace element concentrations](https://doi.org/10.1007/BF00619288)，*Water, Air, & Soil Pollution* 90，281–294|野外与实验室试验发现，即使标称孔径相同，过滤条件及胶体截留也可能改变包括铜在内的滤液浓度。|过滤铜是操作定义。全水样铜与滤液的差值需要结合消解和过滤条件解释，不能直接等同于独立实测的颗粒铜。|
|E10 · Rodríguez-Blanco 等（2018）[Using hysteresis analysis to infer controls on sediment-associated and dissolved metals transport in a small humid temperate catchment](https://doi.org/10.1016/j.jhydrol.2018.08.030)，*Journal of Hydrology* 565，49–60|西班牙小流域 43 场暴雨中，含铜的多金属分析显示，颗粒结合态与溶解态的浓度及流量变化可以不同步。|论文的主要滞回比例综合了多种金属。零散铜样无法单独识别一次洪水的滞回方向。|
|E11 · Caskey 等（2026）[Snowmelt-Activated Shallow Flow Paths Drive Dissolved and Particulate Trace Metal Fluxes in the Provo River, Utah, USA](https://doi.org/10.1002/hyp.70445)，*Hydrological Processes* 40，e70445|美国 Provo River 三站的融雪研究发现，颗粒态痕量金属与浊度相关，溶解态则与荧光溶解性有机物相关。|提供分相对照与有机物监测的依据。相应来源和输移路径有流域特异性，不能据此给 Clark Fork 的铜做来源归因。|
|E12 · Slabon & Hoffmann（2024）[Uncertainties of Annual Suspended Sediment Transport Estimates Driven by Temporal Variability](https://doi.org/10.1029/2022WR032628)，*Water Resources Research* 60，e2022WR032628，§4.1|基于德国 4 站的高频资料重采样，稀疏监测可能漏掉短时洪水输沙，导致年负荷不确定性。|参照序列来自高频浊度换算，研究对象为输沙。离散铜浓度误差不能直接代表全年铜负荷误差。|

## 使用这些证据时最容易出错的两处

**发表公式与本研究构造的对照。** E01 直接估铜的两组公式分别来自表 8 和表 9。将表 7 输出代入表 8 是本次诊断设计。即使两步各保留原偏差校正因子，也不能保证串联后得到无偏均值。对数误差分解中的各项共享变量，不能将其绝对值简单折算为互相独立的因果贡献率。

**设备变更与新颖性。** [Deer Lodge](https://waterdata.usgs.gov/monitoring-location/USGS-12324200/) 和 [Garrison](https://waterdata.usgs.gov/monitoring-location/USGS-12324400/) 的公开站点页列出观测类型与时间范围。核对 2019–20 和 2022–24 水年 USGS 瞬时文件，浊度参数 63680 的时间序列编号在各站分别为 82824 与 241681。这些编号不能识别探头序列号。本轮未核实到 2022 年更换浊度仪的原始记录。根据站号、河名、浊度及铜的组合检索，并检查 [E01 的引用记录](https://api.openalex.org/works?filter=cites%3AW4381623771)，未发现同一站点组合、同一留出期的相同复核。该检索范围不足以支持首创声明。

核验范围为 2026 年 12 月 27 日可查询的公开资料。E01 核对报告正文与表格，E02–E04 核对发布记录、文件或元数据。E05–E12 以期刊论文页面或学术数据库的摘要及可访问正文片段核对论点，用 Crossref 校核书目信息。本表为针对性核查，未做系统综述。
