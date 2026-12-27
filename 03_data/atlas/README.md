# 实测数据审计与选站建议

**建议先在香港平原河 GR1 和锦田河 KT1 研究河水 Cu 的观测关系。** 两站的流量、悬浮固体及 Cu 在同一采样记录内，且 16 年间有较多定量值。若重点是河口分相，应先用珠江口 12 站的表底层样品检查量纲和范围，再补潮周期观测。这两个研究问题需要不同的观测设计。

本目录于 2026-12-27（UTC+8）建立。下列数字来自目录内原始快照及 [prepare.py](prepare.py) 的计算。文末列出的扩展入口只查到资源与方法，未纳入样本计数。

## 1　先复算，再更新数据

项目根目录运行以下命令，Python 3.10 标准库即可。第一条命令可独立检查全部 25 份来源文件，第二条也会在生成表前核验 SHA-256。数值表保存为 UTF-8 BOM CSV。

~~~powershell
python 03_data/atlas/fetch.py --check
python 03_data/atlas/prepare.py
~~~

原始版次、当地下载时间、文件长度、SHA-256 和来源权利条件均见 [sources.csv](sources.csv)。若要重新取得公开资源，可运行下列可选命令。省略文件名则逐个请求全部 25 份。网络重取用 Python urllib，保留已有 refetch 文件。处理程序始终只读 raw，以便离线重现。网页可能动态生成，雨量序列会续更，散列不一致应比较数据内容，再另建快照和清单。该命令没有覆盖原始档案的权限逻辑。

~~~powershell
python 03_data/atlas/fetch.py river-2024.csv
~~~

| 本地文件 | 用途和单位 |
|---|---|
| raw/river-2010.csv 至 river-2025.csv | 16 份 EPD 年度河流原表，每行有水质管制区、河名、站号、采样日期、样本号及水质、流量字段 |
| [processed/hk_river.csv](processed/hk_river.csv) | 主键 station、date（当地日期）、sample_id。q_m3s 为现场流量 m³/s，ss_mgL 为悬浮固体 mg/L，cu、zn、pb、cd、cr、ni、hg 的 _ugL 为 µg/L，ph 为 pH，salinity_psu 按 CSV 表头，turbidity_ntu 为浊度，toc_mgL 为总有机碳 |
| [hk_summary](processed/hk_summary.csv)、[hk_by_station](processed/hk_by_station.csv)、[hk_by_year](processed/hk_by_year.csv) | 总表、按站及按年分金属审计。n 为采样记录数，exact 为直接报数，left 为左删失，missing 为缺测。q_ss_metal_positive 为三项均有正数的行数，q_ss_metal_left 为 Q 和 SS 均为正、金属左删失行数，years_positive、first、last 只按三项正值统计 |
| raw/river-stations.json、[hk_stations](processed/hk_stations.csv) | 香港空间数据共享平台 CSDI，EPSG:4326，lon_E、lat_N 以十进制度表示。本次 82 个点，按 ID 匹配 83 个历史站中的 82 个。TSU3 在 2025 年有 12 条记录但坐标表未收录，不代填。当前站址不证明历史从未迁站 |
| raw/rain-*.csv、[hk_rain_daily](processed/hk_rain_daily.csv)、[hk_rain_pairs](processed/hk_rain_pairs.csv) | 香港天文台三站原始日雨量、2009-12-25 至 2025-12-31 的窗口输入及三个示例站的配对。以 station、date、sample_id 连接主表。rain_1d_mm、rain_3d_mm、rain_7d_mm 分别汇总采样前 1、3、7 个完整日，均排除采样日，避免引入采样后降雨 |
| [marine-2024.csv](raw/marine-2024.csv)、[hk_marine_summary](processed/hk_marine_summary.csv) | 海水文件单独处理，Depth 为表、中、底层类别。盐度 psu、悬浮固体 mg/L、浊度 NTU。水体层次并非独立站点 |
| [原文 HTML 快照](raw/fmars.2021.689890.full)、[pearl_2017](processed/pearl_2017.csv)、[pearl_ratios](processed/pearl_ratios.csv) | 珠江口样品按 station、layer 标识，原表记录值与派生列见第 3 节。HTML 仅作为数据解析底稿，脚本不执行网页代码 |
| [河流](raw/river-dictionary.pdf)、[海水](raw/marine-dictionary.pdf)、[降雨](raw/rain-dictionary.pdf) | 官方字段字典。河流字典的盐度单位标作 ppt，年度 CSV 与 2025 年报为 psu。保留 CSV 标注，跨来源分析前查实测量标度 |

## 2　香港河流、雨量与海水

### 2.1　频率和分析方法

[香港环保署河流历史数据](https://data.gov.hk/en-data/dataset/hk-epd-riverteam-river-water-quality-historical-data-en)目录覆盖 1986–2025 年。本项目取最近 16 个完整日历年度归档，覆盖度随年份变化。2010–2025 年共 15,229 条唯一站点—日期—样本号记录、83 个站号。其中 2020 年仅 665 条，2021 年 887 条，2022 年 917 条，2025 年 984 条。按站号、逐月检查缺口，不把程序频率当成实际采样频率。

[2025 年河流年报](https://www.epd.gov.hk/epd/sites/default/files/epd/english/environmentinhk/water/hkwqrc/files/waterquality/annual-report/riverreport2025.pdf)附录 A、B 列出当年按月采样，现场流量用 Hach FH950，报告限 0.001 m³/s。SS 采用以 APHA 2540 D/E 为基础的 GL-PH-23，报告限 0.5 mg/L。金属采用以 USEPA 6020B 为基础的 ICP-MS 实验室方法。**河流 CSV 和上述方法摘要没有给出所需的过滤、酸消解及全量回收说明，金属列仅记为 EPD 报告浓度。** 对不同年份不能仅据 2025 方法表推定一致。SS 也不能未经比对就等同于全样悬沙浓度 SSC。TOC 不代表 DOC。

### 2.2　定量、删失和缺失必须分开

同一行有流量数值的记录为 9,900 条，其中 22 条为 0，另有 5,329 行流量缺失。SS 有 230 条低于报告限。在 Q 和 SS 均为正且确切报数的 9,692 条中，金属可用性见下表。

| 元素 | 全表直接报数 | 全表左删失 | 同行 Q、SS、金属全部为正 | 同行 Q、SS 为正且金属左删失 |
|---|---:|---:|---:|---:|
| Cu | 11,118 | 4,111 | 6,360 | 3,332 |
| Zn | 10,041 | 5,188 | 6,049 | 3,643 |
| Ni | 8,692 | 6,537 | 4,711 | 4,981 |
| Pb | 3,617 | 11,612 | 2,380 | 7,312 |
| Cr | 3,633 | 11,596 | 1,409 | 8,283 |
| Cd | 1,493 | 13,736 | 1,144 | 8,548 |
| Hg | 19 | 15,210 | 12 | 9,680 |

- 若原值为 “<1”，主数值留空，对应后缀 _lt 记 1，即观测只约束浓度在 [0,1) 内。两列均空通常表示缺失。TR12D 在 2012-07-11 的浊度为 −1.1 NTU，单独标记 flag_negative_turbidity=1 并置空。流量 0 保留在主表。
- 原表铜左删失均为 <1 µg/L，锌为 <10 µg/L。镉同时有 <0.1 与 <1 等记录，应逐行使用上界。训练时若令 log C 服从均值 μ、标准差 σ 的正态分布，左删失点的对数似然贡献为 log Φ[(log L−μ)/σ]，其余采用同一分布的密度。在处理 SS 等删失协变量时，需另行建模或限定解释范围。仅按正数筛选得到的关系受选择偏差影响。
- 现场流量与浓度属于同一采样行，CSV 缺少精确采样时分及断面流速分布。若暂以该样代表断面，瞬时质量率估计为 Q(m³/s) × C(µg/L) mg/s。此处没有连续日流量和事件过程，不能把每月一次的瞬时率直接积分为年负荷。

### 2.3　哪些站有追加研究价值

| 站位 | 总记录 | Q、SS、Cu 正值 | 前 3 日雨量亦完整 | 特点与限制 |
|---|---:|---:|---:|---|
| GR1 平原河 | 191 | 184 | 183 | EPD 英文 River Ganges，位于香港北区。样本盐度最大值 0.7 psu，适合先查径流与悬浮物关系。实测 Q 中位数 0.034、最大 9.5 m³/s，需做极端值影响诊断 |
| KT1 锦田河 | 191 | 183 | 181 | Cu 直接报数 189 条，最大 160 µg/L，盐度最高 3.5 psu，需检查潮汐、排放及异常时点 |
| TR19 大围明渠 | 185 | 171 | 166 | 盐度最高 15.7 psu，可作为盐度干扰敏感性对照，不归类为纯淡水 |
| KN7 启德河 | 184 | 182 | 未配 | Cu 无左删失，Zn 也有 177 条正值配对。盐度最高 11.5 psu，应查水源和潮汐影响 |
| KW3 九华径溪 | 184 | 176 | 未配 | Cd 配对达 178 条，和整体高删失明显不同，值得回查来源、方法及流量代表性，不宜据此推断全港 Cd |

[天文台日雨量](https://data.gov.hk/en-data/dataset/hk-hko-rss-daily-total-rainfall)仅使用标记 C 的完整记录，# 及 *** 不作零处理，窗口中任一天不完整就置空。GR1–打鼓岭 TKL、KT1–石岗 SEK、TR19–沙田 SHA 由地理邻近性选作示例。根据 [天文台 2017 年表 A](https://www.hko.gov.hk/hko/publica/smo/smo2017.pdf#page=34) 与 [CSDI 站址](https://portal.csdi.gov.hk/geoportal/?lang=en&datasetId=epd_rcd_1631502266341_65533)，球面距离约 1.65、2.78、4.30 km。前 7 日雨量亦完整的三项正值配对分别有 178、181、164 条。距离按站点算，没有验证雨量站是否位于上游集水区，点雨量仅作外部代理。正式模型需重划流域、核对站址历史并对比面雨量。

### 2.4　海水与海床

[EPD 海水历史数据](https://data.gov.hk/en-data/dataset/hk-epd-marineteam-marine-water-quality-historical-data-en)本次实际下载 2024 年 94 站 2,922 条分层记录。盐度和浊度均 2,922 条实数，SS 2,901 条实数、21 条左删失。**该文件没有上表七项金属字段。** 适合盐度、SS 和分层背景诊断，切勿直接当作海水 Cu 验证资料。2024 年海水与 2017 年珠江口航次也不能作为同期断面。

[EPIC 海水及沉积物入口](https://cd.epic.epd.gov.hk/EPICRIVER/marine/)提供按水质管制区查询与 CSV 下载。本次只核实沉积物入口及[2025 年报](https://www.epd.gov.hk/epd/sites/default/files/epd/english/environmentinhk/water/hkwqrc/files/waterquality/annual-report/marinereport2025.pdf)第 1 章和附录 E，未下载逐站沉积物原表。2025 年沉积物在 60 站一年采样两次。优先查后海湾和西北水域的站号、采样日期、干重浓度、粒级和有机质，结果可约束床泥库存的空间差异。海床 mg/kg 不能与水中 µg/L 直接相减，半年样也难识别单次再悬浮。

## 3　珠江口溶解态与颗粒反应性组分

[Kong 等，2021，Frontiers in Marine Science，表 1、3 及方法节](https://doi.org/10.3389/fmars.2021.689890)主要研究铍同位素，同时报告 Cu、Cd、Pb。2017 年 5 月 3–8 日期间，珠江八大口门和伶仃洋四站各取表层和近底水，表层约水下 0.5 m，近底层约距河床 0.5–1.5 m。清洗代码读取原文 HTML 表格，把合并单元格中的站位向下补齐，再按站位和水层逐行核对，未对测定值插补。

- 每种金属有 24 条经 0.4 µm 滤膜操作定义的溶解态浓度（_d_ugL），20 条颗粒反应性提取组分（_reactive_ugg）。后者为悬浮物单位质量上经分步浸提得到的组分，含非晶及晶质氧化物等提取部分。其余颗粒残渣未计入。
- 由表 3 的颗粒组分与表 1 的 SS 换算单位水体中的反应性颗粒组分，_reactive_ugL = _reactive_ugg × ss_mgL / 1000。比值 _Rreact_Lkg = 1000 × _reactive_ugg / _d_ugL。以 L1 表层 Cu 为例，颗粒组分 50.4 µg/g、SS 28 mg/L、溶解态 1.62 µg/L，对应 1.4112 µg/L 和约 31,111 L/kg。
- 表 3 的反应性结果在 L3、L4、HM、MD 表层为空，而正文对表 2 铍分析的样品不足说明列 L3、L4、HE、MD。两处对应分析对象不同，原因未核实。保留各表原记录，flag_HE_HM_surface=1 用于保守敏感性检查，不自行交换站名。

| 反应性组分与滤液浓度之比（L/kg） | 表 3 有效配对数 | 中位数 | 最小至最大 | 排除 HE、HM 表层后中位数（19 对） |
|---|---:|---:|---:|---:|
| Cu | 20 | 54,169 | 22,087–345,269 | 51,092 |
| Cd | 20 | 12,303 | 2,004–52,683 | 11,400 |
| Pb | 20 | 627,307 | 78,446–1,920,680 | 607,292 |

这些比值是本项目从表格换算的描述统计，不能代替全颗粒平衡 Kd，不能据此校准吸附速率。不同元素的提取回收率、颗粒组成、潮时、盐度和来源可能共同影响比值。站内表底层有关联，20 对不能视为 20 个独立站。现有报告不能恢复每个站的精确潮相和同步断面 Q。正式河口试验建议同潮段重复表底层取样，并同步分析过滤、未过滤可回收、悬沙全消解和提取组分，配测盐度、流速剖面、浊度、粒径、有机碳与氧化还原条件。

## 4　国内外补充来源与获取边界

| 资源与官方入口 | 本次核实内容 | 使用顺序与缺口 |
|---|---|---|
| [中国环境监测总站地表水网](https://www.cnemc.cn/zzjj/jcwl/shjjcwl_699/202507/t20250709_1123128.shtml) | “十四五”监测说明列出 Cu、Zn、Cd、Pb、Hg、Cr(VI) 等实验室项目，9 项基础自动指标不含这些金属 | 先询问目标断面 X 项、原始数值和样品标识。不能据国家实验室项目名单承诺所有断面都有同步连续金属数据。未取得逐站历史原表 |
| [珠江水利委员会 2024 泥沙公报](https://www.pearlwater.gov.cn/zwgkcs/lygb/nsgb/202509/P020250909563693514737.pdf) | 表 2-1 等可查高要、石角、博罗等控制站径流与输沙特征 | 可查量级与季节总量。不能把上游控制站年输沙分配到八大口门或用于复原 2017 航次 |
| [深圳市水文数据申请答复](https://www.sz.gov.cn/hdjlpt/detail?pid=3004727&via=pc) | 主管部门说明公益事业申请需服务申请函和数据使用安全声明，列站名、类别、时间、用途、证明材料等 | 仅为深圳地区公开案例，其他地区向相应管理方确认。未申请、未取得历史日流量 |
| [香港天文台潮位](https://data.gov.hk/en-data/dataset/hk-hko-rss-latest-tidal-info/resource/5cc3b460-c7e2-406a-9328-d7c6b05a5812) | 最新潮汐资料有尖鼻咀等站点 | 只核实最新入口。历史航次需另取同期实测潮位，核实时间基准、垂直基准、风暴增水与站间相位差。天文预报潮位须单列 |
| [珠江口 PANGAEA 水文调查](https://doi.org/10.1594/PANGAEA.928389) | Ma 等公开的珠江口水文调查数据目录 | 可补充河口背景，非本目录 2017 年同一航次的证明。需逐一比较经纬度、深度、日期和参数 |
| [美国 Water Quality Portal](https://waterqualitydata.us/)、[WQX 3.0](https://waterqualitydata.us/beta/) | 离散监测数据。旧 WQX 2.2 页面明确不含 2024-03-11 之后新增的 USGS 数据 | 用 3.0 或直接核对 USGS 的新版服务。保留活动编号、样品介质、过滤、单位、报告限与质量标志，防止跨数据提供方重复。美国主案例另见项目主报告 |
| [英格兰 Water Quality Explorer](https://environment.data.gov.uk/dataset/8034d47a-ba8a-4978-aca0-bd5d6e870536)、[小溪网实验室方法](https://environment.data.gov.uk/api/file/download?fileDataSetId=d7b43c60-b2b4-49da-8bdf-61b45326d02c&fileName=Small+Streams+Network+Field+and+Laboratory+Method+Summary.pdf)、[NRFA](https://nrfa.ceh.ac.uk/data/use-nrfa-data/nrfa-api) | 英格兰水质档案自 2000 年起。小溪网方法列 Cu 溶解态代码 6450、总量代码 6452，例行与低浓度方法报告限不同。英国 NRFA 有日流量、集水区日雨量等 | 以采样 ID 与分析法交叉核查代码，匹配同河段水文站，检查中间支流和排放。未实际取得同样品、同河段交集数 |
| [联合国 GEMStat](https://gemstat.org/data-gemstat/data-portal/)、[Zenodo 开放子集](https://doi.org/10.5281/zenodo.13881899) | 公开许可子集可在 Zenodo 下载，门户页面注明下载站数限制和大批量申请渠道 | 适合跨国筛查。各国分析口径和覆盖不同，清点可配对形态和同期流量后再定研究设计 |

**补数据优先级。** 第一，向 EPD 或项目合作方确认金属过滤与消解、流量测算、代表性和站点历史。第二，锁定同河段连续水文站和浊度记录，组织雨前、涨水、峰值、退水期间的配对采样。第三，有独立验证航次、潮流和水深地形后再确定二维或三维河口模型。没有连续 Q 时可先完成观察性浓度研究。

## 5　来源权利与再利用

香港资料来源为香港特别行政区政府环境保护署、香港天文台、DATA.GOV.HK 及 CSDI。香港特别行政区政府及相关机构保有数据知识产权。依[开放数据平台使用条款](https://data.gov.hk/en/terms-and-conditions)使用，转载时须保留明确来源、政府及有关机构权利和平台署名，并核对后续变更及第三方服务条款。香港水质原表未改写，派生表经过本项目字段筛选、标记、配对及汇总，政府机构未为项目结论背书。

珠江口表格来源为 Kong, W., Zhou, L., Aumaître, G., Bourlès, D., & Keddadouche, K. (2021). [Dissolved and Particulate Beryllium Isotopes in the Pearl River Estuary: Their Geochemical Behavior in Estuarine Water and Potential Contributions From Anthropogenic Sources](https://doi.org/10.3389/fmars.2021.689890). *Frontiers in Marine Science, 8*, 689890. © 2021 原作者，原文 CC BY。此处对原表进行筛选、配对、换算和重新汇总，保留出处及原表不确定性。
