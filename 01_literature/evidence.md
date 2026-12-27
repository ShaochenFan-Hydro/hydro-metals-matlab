# 证据表与文献定位

按科学问题归组，同一条目可在报告、CSV 和 BibTeX 中用 L 编号检索。F 表示已核读正文相关段落，A 表示只据摘要或出版页面摘录。两者描述查阅深度，不能代替质量评级。表格末列为本项目判断。

[检索与筛选](README.md) · [完整字段](evidence.csv) · [文献管理器导入](references.bib)

## 流域负荷

| 研究与证据位置 | 对本课题有用的结果 | 适用范围与验证缺口 |
|---|---|---|
| **L01** [Meng 2018](https://www.sciencedirect.com/science/article/pii/S0048969717325305)<br>浏阳河上游 · Zn、Cd<br>模型与观测 · A<br>摘要及模型目标 | 在 SWAT 中增设金属过程，区分土壤反应、不同水路及侵蚀输出，水体中处理沉降、再悬浮、扩散与埋藏。 | 针对矿区的研究代码。不能凭此推定标准 SWAT+ 自带模块，也未证实可分辨暴雨峰值。 |
| **L02** [Zhou 2020](https://hero.epa.gov/reference/6701859/)<br>浏阳河上游 · Zn<br>模型与不确定性 · A<br>EPA HERO 6701859 摘要 | 增加大气沉降、农业输入和作物吸收，用六年日流量、日泥沙及按月观测日的 Zn 负荷约束 SWAT-HM。河床沉积物年汇估计为 5.1–42 吨。 | 区间是模型推算。与 L01 研究区和模型同源，稀疏金属样本不能独立检验连续通量。 |
| **L03** [Zhou 2023](https://pubmed.ncbi.nlm.nih.gov/36801696/)<br>湘江 · Cd<br>源清单与模型 · A<br>PubMed 36801696 摘要 | 结合排放清单重建 2000–2015 年源至河网及入洞庭湖通量，模拟中土壤侵蚀占重要位置，只有部分输入抵达湖泊。 | 依赖排放历史与河床滞留假设。不能把输入量直接当断面输出，也不能直接移植比例。 |
| **L06** [Qiao 2019](https://www.sciencedirect.com/science/article/abs/pii/S1001074217330474)<br>广西环江 · 土壤金属<br>SWAT 外接模型 · A<br>摘要及研究目标 | 把径流量、产沙量与土壤 pH、粒径及溶解与吸附浓度联系，讨论汇水面积阈值对模拟的影响。 | 坡面迁移和河网再加工是两个问题，坡面输出不能直接替代下游断面负荷。 |
| **L07** [Jiao 2014](https://pubmed.ncbi.nlm.nih.gov/25169808/)<br>农业流域 · Pb、Cu、Cr、Ni<br>泥沙地球化学与 SWAT · A<br>PubMed 25169808 摘要 | 颗粒金属流失的空间格局更接近土壤流失，单看土壤金属含量容易错判高贡献区。 | 分析对象偏向颗粒部分，不能据此推断溶解态。可将产沙量乘颗粒含量设为低复杂度基线。 |

## 河道耦合

| 研究与证据位置 | 对本课题有用的结果 | 适用范围与验证缺口 |
|---|---|---|
| **L04** [Garneau 2015](https://www.sciencedirect.com/science/article/pii/S0304380014004268)<br>法国加龙河 · 多金属<br>实测与机理模型 · A<br>摘要，河段与流况对比 | 在约 80 km 河段以约 80 和 800 m³/s 两种流况对照水动力、悬沙和金属两相。结果提示暂存、冲淤和底泥延迟供给的重要性。 | 两种流况提供约束，尚不足以推出所有洪水的迟滞规律，河型变化与外源输入也可产生时滞。 |
| **L08** [Garneau 2017](https://www.sciencedirect.com/science/article/pii/S1364815216309628)<br>法国加龙河 · 多金属<br>水动力与化学平衡 · A<br>摘要及耦合方法摘录 | MOHID 与 WHAM 耦合，对比固定 Kd。作者先校水流与输沙，再引入化学分配，指出河床地貌和日内 pH 变化的重要性。 | 以平衡闭合代替有限速率反应有时间尺度要求。与 L04 同一区域，不能视为独立流域重复。 |
| **L09** [Shrestha 2018](https://doi.org/10.3390/environments5040048)<br>比利时 Zenne 河 · Cu、Cd、Zn、Pb<br>多模型联算 · F<br>表 4、§4，PDF 第 12、19–20 页 | 通过 OpenMI 连接 SWAT、SWMM、水温、水质、泥沙和金属模块，按环境变量估计分配系数。总浓度较易再现，但两相验证数据有限，Zn 分配系数回归效果欠佳。 | 该研究已尝试动态分配。新研究需检验同等输入条件下的样本外增益。总量拟合不能替代相态验证。 |
| **L10** [Grard 2025](https://doi.org/10.3390/w17131876)<br>欧洲 Mosel 和 Meuse 河 · Cu、Zn<br>分粒级水沙模型 · F<br>摘要、§4，PDF 第 17–18 页 | MicMod 为不同粒级设置沉速和分配系数，同时表示水柱和河床。作者认为低流量时显式保留细粒级有助于描述金属浓度。 | 以低流量为重点，洪水期是否值得增加多个粒组仍需独立数据和复杂度对照。 |
| **L20** [Huang 2010](https://files.sciengine.com/pdfs/1674-7259/NW8mm84Gdbp2HvCY5.pdf)<br>冲积河流 · 理论与简化 Cd 算例<br>控制体推导 · F<br>中文对应版 pp.517–520，式（4）、（7）–（9），p.523 | 黄岁樑将悬移质、推移质和床沙的输移、吸解附与金属守恒联系起来，可用来核对床水交换方向和省略推移质的条件。 | 简化算例主要用于解释机制。引用的 DOI 对应英文版，具体式号与页码取自中文刊文《冲积河流重金属污染物迁移转化数值模拟控制方程及其物理意义》。 |
| **L22** [樊新建 2026](https://scan.cbpt.cnki.net/portal/journal/portal/client/paper/453175c3df314fcf3b1c0dd20e520a47)<br>刘家峡水库 · Cu、Zn<br>采样与二维模型 · A<br>《水生态学杂志》网页摘要，47(2) | 以 2022 年 7–10 月现场调查和 MIKE 21 模型讨论不同入库流量与泥沙条件下 Zn、Cu 空间响应。 | 蓄水期水库与潮汐河口边界不同。摘要未提供足以复核独立验证的全套资料。 |

## 监测与推断

| 研究与证据位置 | 对本课题有用的结果 | 适用范围与验证缺口 |
|---|---|---|
| **L05** [Ellison 2023](https://pubs.usgs.gov/publication/sir20235021/full)<br>美国 Clark Fork · 多元素<br>双站实测与回归 · F<br>报告 p.63，Summary，PDF 第 75 页 | 12324200 和 12324400 站 2019–20 水年，浊度对多种金属和悬沙的解释力高于流量。声学设备漂移使其未进入连续估算，As 的相关性也弱于多种金属。 | 拟合优度不是跨年样本外能力。应区分站点、仪器、过滤状态和估计值，避免用回归生成的序列反向验证回归。 |
| **L13** [Horowitz 1996](https://pubs.usgs.gov/publication/70018408)<br>水样过滤 · 痕量元素<br>现场和实验室检验 · A<br>USGS 70018408 摘要 | 0.45 μm 过滤定义具有操作性，除孔径外，膜、过滤体积及样品悬沙状况也会改变滤液测值。 | 滤液不等于自由离子。多站资料需要保留方法和处理条件，无法核对时应分层或剔除。 |
| **L25** [Han 2013](https://pubmed.ncbi.nlm.nih.gov/23870434/)<br>日本河流 · Ni、Cu、Zn、Pb<br>DGT 与 WHAM 对比 · A<br>PubMed 23870434 摘要 | 用薄膜扩散梯度技术对照 WHAM 7.0，Pb 计算结果依赖铁或铝氢氧化物活性表面的设定。 | DGT 反映操作定义下的可补给部分，不可将其直接等同于游离离子、过滤浓度或全部生物效应。 |
| **L27** [Stone 2024](https://pubs.usgs.gov/publication/ofr20241049/full)<br>美国 USGS Kansas · 通用水质<br>统计方法报告 · F<br>报告 pp.3–4、附录 1–2 | 报告区别直接传感关系和探索性代理关系，强调覆盖解释变量范围、记录异常点剔除理由以及保留普通回归和删失模型档案。 | 仅作方法依据。当地发布规则中的样本阈值不是所有站点或洪水高频采样的通用标准。 |
| **L34** [Baken 2011](https://pubmed.ncbi.nlm.nih.gov/21405071/)<br>不同淡水 DOM · Cu、Cd、Ni、Zn<br>分离与络合试验 · A<br>PubMed 21405071 摘要 | 将 23 份 DOM 样品的 pH 和离子组成控制一致，单位有机碳的 Cu 结合能力仍相差约 4 倍，说明 DOM 性质也很重要。 | DOC 只有总量信息。城市配体输入可能使以天然腐殖质为基础的系数失效。 |

## 洪水与颗粒

| 研究与证据位置 | 对本课题有用的结果 | 适用范围与验证缺口 |
|---|---|---|
| **L11** [Chen 2024](https://pubmed.ncbi.nlm.nih.gov/37992843/)<br>黄河小浪底至河口 · 多金属<br>人工洪水追踪 · A<br>PubMed 37992843 摘要 | 2018 调水调沙期间，沿程 Fe/Mn 氧化物结合部分及 Cd、Pb 释放出现变化，河口细颗粒重新捕集金属。 | 人为脉冲和天然降雨洪水的泥沙来源不同。分级提取的化学组分不能一一对应运输速率。 |
| **L12** [Baborowski 2004](https://hess.copernicus.org/articles/8/135/2004/)<br>德国易北河 · 多金属<br>洪水逐日监测 · A<br>期刊摘要，论文 pp.135–150 | 2002 年洪水中，Cu、Zn 等的峰值随颗粒干重峰出现，Pb、Cd 等则更接近粒子数峰，溶解组分较长时间维持高值。 | 单站逐日监测可能遗漏小时级变化，不能把峰时对应直接解释为吸附速率。 |
| **L23** [Wang Danyang 2026](https://www.sciencedirect.com/science/article/abs/pii/S0022169426017518)<br>青藏高原 Duoma 河 · 多金属<br>不同补给类型河段对比 · A<br>摘要，单位质量与单位体积对比 | 在不同水源补给河段，按颗粒质量归一化的金属含量与按水体体积计的颗粒金属浓度可出现不同排序。 | 不能把高颗粒含量等同于高水体浓度或高输出。Crossref 的人名字段可能按中文姓名顺序倒置，引用保留原始记录。 |
| **L24** [Chalov 2020](https://doi.org/10.3390/w12051345)<br>色楞格河下游和三角洲 · 多金属<br>垂向观测与水沙分选 · F<br>§5，PDF 第 14–15 页 | 主河道与三角洲分流汊的垂向颗粒金属分选程度不同，研究将其与流速、粒径及近底交换联系。 | 表层点样不必然代表通量平均浓度。该河通向湖泊，垂向水沙证据不可直接外推为盐度作用。 |
| **L26** [Rodríguez-Blanco 2018](https://www.sciencedirect.com/science/article/pii/S0022169418306267)<br>湿润温带小流域 · Al、Fe、Mn、Cu<br>降雨事件浓度–流量滞回 · A<br>摘要及事件分析摘录 | 比较颗粒伴生和溶解金属的浓度–流量环及冲刷差异，可据此设计涨落水同流量采样。 | 环方向还受源区距离、支流时滞和前期水分影响，不能单凭环形锁定来源。 |
| **L33** [Lynch 2017](https://link.springer.com/article/10.1007/s11368-016-1646-4)<br>英国污染河岸沉积物 · Zn<br>干湿交替中尺度试验 · F<br>摘要、正文表 3 相关讨论与结论 | 长时间干燥后的初次淹没可溶解累积的锌盐，更长的积水期则涉及 Mn 氧化物还原溶解，复氧后可能再吸附。 | 河岸实验结果不能直接替代河床通量。监测需记录干旱时长、积水时长与氧化还原代理。 |
| **L35** [Ciszewski 2016](https://pubmed.ncbi.nlm.nih.gov/27397942/)<br>河道与洪泛平原 · 多金属<br>叙述综述 · A<br>PubMed 27397942 摘要 | 梳理历史金属在洪水中的输送、分选、河岸侵蚀、漫滩储留和再动员，强调水位变动及工程改造会改变储库作用。 | 作为机制背景，不能与其中的原始研究重复计算为独立样本。 |

## 河口混合

| 研究与证据位置 | 对本课题有用的结果 | 适用范围与验证缺口 |
|---|---|---|
| **L14** [Thouvenin 1997](https://www.sciencedirect.com/science/article/abs/pii/S0304420397000315)<br>法国卢瓦尔河口 · Cd<br>形态模型与敏感性 · A<br>摘要，敏感性结论 | 计算 Cd 与氯、硫酸根及氢氧根等络合，结果对吸附常数、初始颗粒 Cd 和盐度、悬沙分布敏感。 | 若盐度与浊度最大带位置尚有系统偏差，直接调 Kd 可能补偿水动力误差。 |
| **L15** [Hao 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7320025/)<br>高岭石、伊利石、蒙脱石 · Cd<br>吸附实验与光谱 · F<br>正文 pp.2、4、8–9 | 对比不同 pH 和离子强度，实验中离子强度升高对吸附的抑制可超过 pH 升高的促进作用，黏土因而可能向水体释放 Cd。 | 纯矿物结果不能直接作为天然混合悬沙的净交换参数，有机质与竞争离子可改变方向或数量。 |
| **L16** [Turner 1993](https://www.sciencedirect.com/science/article/pii/S0272771483710012)<br>盐度梯度 · Cd、Zn、Cs<br>分配及质量平衡 · A<br>摘要，分配与解吸 | Cd 的 Kd 随盐度上升而降低，解释涉及氯络合。Zn 的响应与 Cd 不同，pH 条件可能改变响应。 | 不能把一个元素的 Kd–盐度关系套给另一个元素，难交换库也不宜并入瞬时平衡池。 |
| **L17** [Xie 2020](https://pubmed.ncbi.nlm.nih.gov/32544790/)<br>珠江口 · 溶解和胶体痕量金属<br>水样分级监测 · A<br>PubMed 32544790 摘要 | 分级比较溶解与胶体金属随时间变化，指出多源输入以及水文和地球化学过程共同影响河口分布。 | 多端元混合可能造成表观非保守分布。加第三相之前，应核对分级方法和可用样本量。 |
| **L18** [Wang 2012](https://mel2.xmu.edu.cn/member/upload_paper/2013319152650-hLsNER.pdf)<br>珠江口 · Cu、Cd、Mn<br>河流、地下水及河口调查 · A<br>首页摘要，2009 年 5–8 月 | 联测溶解金属、氧和碳酸盐体系。部分地下水和河口水出现较高 Cu、Cd，研究提出氯诱导解吸、硫化物氧化和矿物溶解等解释。 | 这些过程存在竞争，单靠盐度和浓度不能确定各自贡献。需排查地下水这一额外端元。 |
| **L19** [Sholkovitz 1978](https://www.sciencedirect.com/science/article/abs/pii/0012821X78900432)<br>河海水混合 · 多金属<br>混合絮凝实验 · A<br>摘要，0.4 μm 预过滤混合试验 | 部分金属如 Cu 的盐度相关去除表现与 Fe 和腐殖酸近似，提示混合诱导絮凝可去除部分滤过态组分。 | 实验中的滤过态含胶体。该现象与 Cd 可能解吸并不互斥，须按元素、载体和条件检验。 |
| **L21** [廖宝淦 2021](https://files.sciengine.com/pdfs/1007-6336/5EB1A73106684320BD3C28AC44BEB85A.pdf)<br>珠江口磨刀门 · Cu、Cd、Pb、Zn 等<br>盐水上溯航次 · F<br>§2.2.2、图 4、表 3 及 p.15 | 2018 年 1 月，Cu、Cd、Ni、Zn 的溶解浓度在混合区较高。表 3 中其与盐度及 SSC 的简单相关均未达显著，Pb 等则不同。 | 仅一个航次。空间均值峰、两相分配随盐度改变和溶解浓度与盐度线性相关是三个不同命题。 |
| **L28** [Fang 2016](https://pubmed.ncbi.nlm.nih.gov/26521090/)<br>杭州湾 · Cu、Cd、Zn、Pb、Ni 等<br>水沙与表面络合 · A<br>PubMed 26521090 摘要 | 在水动力、颗粒物和金属传输中加入表面络合、沉降再悬浮与海床层间交换，示例包含放射性核素意外排放。 | 核素案例不能当作 Cu/Cd 两相现场验证。该工作支持建模结构，摘要不足以核定各元素预测精度。 |
| **L32** [Masson 2011](https://pubmed.ncbi.nlm.nih.gov/21303715/)<br>法国吉伦特河口淡水段 · Cu<br>三站年内分级监测 · A<br>PubMed 21303715 摘要 | 小于 0.02 μm 组分的 Cu 增加与有机质降解相关。质量平衡推算颗粒和胶体库可向该组分供给 Cu。 | 分级阈值和常见 0.45 μm 过滤不同。即使未进入盐水区，组分也会改变，不能把沿程变化全部归因于盐度。 |

## 特定软件先例

| 研究与证据位置 | 对本课题有用的结果 | 适用范围与验证缺口 |
|---|---|---|
| **L29** [Ciffroy 2000](https://www.sciencedirect.com/science/article/abs/pii/S0304380099001829)<br>塞纳河 · Cu<br>历史版本模型应用 · A<br>摘要，参数确定与应用 | TELEMAC 2D–SUBIEF–MICROPOL 用于铜迁移。需确定悬沙–流量关系、沉速、临界沉积剪应力与吸解附速率。 | 2000 年软件组合与当代 WAQTEL 版本不同。旧文参数与配置不能按原文件直接移植。 |
| **L30** [Amama 2022](https://hdl.handle.net/20.500.11970/110863)<br>卢瓦尔河口 · 微污染物<br>会议技术文与算例 · F<br>会议论文 pp.237–245，摘要、引言及过程定义 | WAQTEL-MICROPOL 在水、悬沙和床沙间处理交换，讨论一步和含慢交换位点的两步反应、解析测试与河口算例。 | 规定上游浓度和试验参数的情景不能证明现场金属预测性能。需核实具体代码版本和泥沙模块接口。 |
| **L31** [Tian 2026](https://www.mdpi.com/2077-1312/14/23/2222)<br>西沙近岸 · 溶解 Cu<br>三维被动示踪情景 · F<br>PDF 第 11、30 页 | FVCOM DYE 将防污涂层释放的铜作为被动保守示踪物，原文明确未模拟有机络合、颗粒吸附及床水作用。 | 可用于初筛海流控制的扩散范围。无法据此推断形态、生物有效性或长期底泥累积。 |

## 书目

以下列第一作者和正式出版年。全体作者、原始 DOI、期卷页见 CSV 或 BibTeX。无 DOI 或未核实者保留出处。

**L01** Meng 等 (2018). [A heavy metal module coupled with the SWAT model and its preliminary application in a mine-impacted watershed in China](https://doi.org/10.1016/j.scitotenv.2017.09.179). Science of The Total Environment, 613-614, 1207-1219 · DOI 10.1016/j.scitotenv.2017.09.179。

**L02** Zhou 等 (2020). [Uncertainty-based metal budget assessment at the watershed scale: Implications for environmental management practices](https://doi.org/10.1016/j.jhydrol.2020.124699). Journal of Hydrology, 584, 124699 · DOI 10.1016/j.jhydrol.2020.124699。

**L03** Zhou 等 (2023). [Integrated assessment of land-to-river Cd fluxes and riverine Cd loads using SWAT-HM to guide management strategies](https://doi.org/10.1016/j.jenvman.2023.117501). Journal of Environmental Management, 334, 117501 · DOI 10.1016/j.jenvman.2023.117501。

**L04** Garneau 等 (2015). [Modelling of trace metal transfer in a large river under different hydrological conditions (the Garonne River in southwest France)](https://doi.org/10.1016/j.ecolmodel.2014.09.011). Ecological Modelling, 306, 195-204 · DOI 10.1016/j.ecolmodel.2014.09.011。

**L05** Ellison 等 (2023). [Application of surrogate technology to predict real-time metallic-contaminant concentrations and loads in the Clark Fork near Grant-Kohrs Ranch National Historic Site, Montana, water years 2019–20](https://doi.org/10.3133/sir20235021). Scientific Investigations Report, 2023-5021 · DOI 10.3133/sir20235021。

**L06** Qiao 等 (2019). [Development of a model to simulate soil heavy metals lateral migration quantity based on SWAT in Huanjiang watershed, China](https://doi.org/10.1016/j.jes.2018.06.020). Journal of Environmental Sciences, 77, 115-129 · DOI 10.1016/j.jes.2018.06.020。

**L07** Jiao 等 (2014). [Combine the soil water assessment tool (SWAT) with sediment geochemistry to evaluate diffuse heavy metal loadings at watershed scale](https://doi.org/10.1016/j.jhazmat.2014.07.081). Journal of Hazardous Materials, 280, 252-259 · DOI 10.1016/j.jhazmat.2014.07.081。

**L08** Garneau 等 (2017). [Modelling trace metal transfer in large rivers under dynamic hydrology: A coupled hydrodynamic and chemical equilibrium model](https://doi.org/10.1016/j.envsoft.2016.11.018). Environmental Modelling & Software, 89, 77-96 · DOI 10.1016/j.envsoft.2016.11.018。

**L09** Shrestha 等 (2018). [Trace Metal Modelling of a Complex River Basin Using the Suite of Models Integrated in the OpenMI Platform](https://doi.org/10.3390/environments5040048). Environments, 5(4), 48 · DOI 10.3390/environments5040048。

**L10** Grard 等 (2025). [Modelling Trace Metals in River and Sediment Compartments to Assess Water Quality](https://doi.org/10.3390/w17131876). Water, 17(13), 1876 · DOI 10.3390/w17131876。

**L11** Chen 等 (2024). [Accumulation and migration of particulate trace metals by artificial flood event of the Yellow River: From Xiaolangdi reservoir to estuary](https://doi.org/10.1016/j.scitotenv.2023.168614). Science of The Total Environment, 912, 168614 · DOI 10.1016/j.scitotenv.2023.168614。

**L12** Baborowski 等 (2004). [Behaviour of suspended particulate matter (SPM) and selected trace metals during the 2002 summer flood in the River Elbe (Germany) at Magdeburg monitoring station](https://doi.org/10.5194/hess-8-135-2004). Hydrology and Earth System Sciences, 8(2), 135-150 · DOI 10.5194/hess-8-135-2004。

**L13** Horowitz 等 (1996). [The effect of membrane filtration on dissolved trace element concentrations](https://doi.org/10.1007/bf00619288). Water, Air, & Soil Pollution, 90(1-2), 281-294 · DOI 10.1007/bf00619288。

**L14** Thouvenin 等 (1997). [Modelling of pollutant behaviour in estuaries: Application to cadmium in the Loire estuary](https://doi.org/10.1016/s0304-4203(97)00031-5). Marine Chemistry, 58(1-2), 147-161 · DOI 10.1016/s0304-4203(97)00031-5。

**L15** Hao 等 (2020). [Clay minerals as a source of cadmium to estuaries](https://doi.org/10.1038/s41598-020-67279-w). Scientific Reports, 10(1), 10417 · DOI 10.1038/s41598-020-67279-w。

**L16** Turner 等 (1993). [Application of the KD Concept to the Study of Trace Metal Removal and Desorption During Estuarine Mixing](https://doi.org/10.1006/ecss.1993.1001). Estuarine, Coastal and Shelf Science, 36(1), 1-13 · DOI 10.1006/ecss.1993.1001。

**L17** Xie 等 (2020). [Contrasting temporal dynamics of dissolved and colloidal trace metals in the Pearl River Estuary](https://doi.org/10.1016/j.envpol.2020.114955). Environmental Pollution, 265, 114955 · DOI 10.1016/j.envpol.2020.114955。

**L18** Wang 等 (2012). [Occurrences of dissolved trace metals (Cu, Cd, and Mn) in the Pearl River Estuary (China), a large river-groundwater-estuary system](https://doi.org/10.1016/j.csr.2012.10.009). Continental Shelf Research, 50-51, 54-63 · DOI 10.1016/j.csr.2012.10.009。

**L19** Sholkovitz (1978). [The flocculation of dissolved Fe, Mn, Al, Cu, Ni, Co and Cd during estuarine mixing](https://doi.org/10.1016/0012-821x(78)90043-2). Earth and Planetary Science Letters, 41(1), 77-86 · DOI 10.1016/0012-821x(78)90043-2。

**L20** Huang (2010). [Equations and their physical interpretation in numerical modeling of heavy metals in fluvial rivers](https://doi.org/10.1007/s11431-009-0389-5). Science China Technological Sciences, 53(2), 548-557 · DOI 10.1007/s11431-009-0389-5。

**L21** 廖宝淦 等 (2021). [珠江口磨刀门水体中重金属分布、分配特征及其影响因素](https://files.sciengine.com/pdfs/1007-6336/5EB1A73106684320BD3C28AC44BEB85A.pdf). 海洋环境科学, 40(1), 8-15。

**L22** 樊新建 等 (2026). [基于二维模型的挟沙水流重金属运移数值模拟](https://doi.org/10.15928/j.1674-3075.202310210291). 水生态学杂志, 47(2), 224-234 · DOI 10.15928/j.1674-3075.202310210291。

**L23** Wang Danyang 等 (2026). [Responses of heavy metal concentrations and partitioning to water-source-associated suspended sediment gradients in a Tibetan Plateau river](https://doi.org/10.1016/j.jhydrol.2026.136654). Journal of Hydrology, 681, 136654 · DOI 10.1016/j.jhydrol.2026.136654。

**L24** Chalov 等 (2020). [Hydrodynamic Controls of Particulate Metals Partitioning Along the Lower Selenga River—Main Tributary of The Lake Baikal](https://doi.org/10.3390/w12051345). Water, 12(5), 1345 · DOI 10.3390/w12051345。

**L25** Han 等 (2013). [Evaluation of trace metals bioavailability in Japanese river waters using DGT and a chemical equilibrium model](https://doi.org/10.1016/j.watres.2013.05.025). Water Research, 47(14), 4880-4892 · DOI 10.1016/j.watres.2013.05.025。

**L26** Rodríguez-Blanco 等 (2018). [Using hysteresis analysis to infer controls on sediment-associated and dissolved metals transport in a small humid temperate catchment](https://doi.org/10.1016/j.jhydrol.2018.08.030). Journal of Hydrology, 565, 49-60 · DOI 10.1016/j.jhydrol.2018.08.030。

**L27** Stone 等 (2024). [Methods for computing water-quality concentrations and loads at sites operated by the U.S. Geological Survey Kansas Water Science Center](https://doi.org/10.3133/ofr20241049). Open-File Report, 2024-1049 · DOI 10.3133/ofr20241049。

**L28** Fang 等 (2016). [Environmental assessment of heavy metal transport and transformation in the Hangzhou Bay, China](https://doi.org/10.1016/j.jhazmat.2015.09.060). Journal of Hazardous Materials, 302, 447-457 · DOI 10.1016/j.jhazmat.2015.09.060。

**L29** Ciffroy 等 (2000). [A model simulating the transport of dissolved and particulate copper in the Seine river](https://doi.org/10.1016/s0304-3800(99)00182-9). Ecological Modelling, 127(2-3), 99-117 · DOI 10.1016/s0304-3800(99)00182-9。

**L30** Amama 等 (2022). [Micropollutant and sediment interaction models using WAQTEL-MICROPOL module](https://hdl.handle.net/20.500.11970/110863). Proceedings of the XXVIIIth TELEMAC User Conference, 237-245。

**L31** Tian 等 (2026). [Environmental Screening for Shore-Based Ocean Thermal Energy Conversion Site Selection: FVCOM Modeling of Copper Dispersion in the Xisha Sea](https://doi.org/10.3390/jmse14232222). Journal of Marine Science and Engineering, 14(23), 2222 · DOI 10.3390/jmse14232222。

**L32** Masson 等 (2011). [Copper addition by organic matter degradation in the freshwater reaches of a turbid estuary](https://doi.org/10.1016/j.scitotenv.2011.01.022). Science of The Total Environment, 409(8), 1539-1549 · DOI 10.1016/j.scitotenv.2011.01.022。

**L33** Lynch 等 (2017). [Critical control of flooding and draining sequences on the environmental risk of Zn-contaminated riverbank sediments](https://doi.org/10.1007/s11368-016-1646-4). Journal of Soils and Sediments, 17(11), 2691-2707 · DOI 10.1007/s11368-016-1646-4。

**L34** Baken 等 (2011). [Metal Complexation Properties of Freshwater Dissolved Organic Matter Are Explained by Its Aromaticity and by Anthropogenic Ligands](https://doi.org/10.1021/es103532a). Environmental Science & Technology, 45(7), 2584-2590 · DOI 10.1021/es103532a。

**L35** Ciszewski 等 (2016). [A Review of Flood-Related Storage and Remobilization of Heavy Metal Pollutants in River Systems](https://doi.org/10.1007/s11270-016-2934-8). Water, Air, & Soil Pollution, 227(7), 239 · DOI 10.1007/s11270-016-2934-8。

