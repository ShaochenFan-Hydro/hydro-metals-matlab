> **v1.0 背景资料**　本文保留当时的样本口径与页码。[查看 v2.0 结果与说明](README.md)。

# 结果表怎么读

主报告中的数字来自一次固定数据快照。最小复算命令见[项目入口](../README.md)。表头保持英文，避免单位和列名编码混淆。各图为可缩放 SVG，已内嵌在离线 HTML 与 PDF 中。

## 美国四站

- [质量筛选](us_qc.csv) 按站列出下载总行数、窗口内全水样可回收铜数、常规样、有效样及四项配齐数。WQP 与 2023 水年合并后的 [主表](us_pairs.csv) 共 143 行，单位与符号见[数据说明](../03_data/clark/README.md)。
- [拟合系数](us_fits.json) 每站一个对象。Q_only、S_only、QS 分别对 ln U 拟合，依次是截距、对应的自然对数斜率，QS 列的顺序为 Q、SSC。phase 前两项为 ln F 对 ln Q 的截距与斜率，末项为训练期 (U−F)/SSC 中位数。Q 取 m³/s，U、F 取 µg/L，SSC 取 mg/L。对数相对于这些固定单位中的 1 计算。结果用 exp 回变换，不做均值偏差校正。
- [留出预测](us_predictions.csv) 的 site 为评价站，training_site 为系数来源。同一观测在使用本站系数和 Deer Lodge 系数时可能出现两行。Q_extrap 和 S_extrap 表示超出训练最小、最大范围，均为 False 也不能保证处于联合分布内。F_Q 和 F_QS 只和 F 比较。
- [主指标](us_metrics.csv) 先筛 site 与 fit 相等即得到当地训练结果。start_wy=2019 合并 2019、2020 水年，2023 为独立发布期。MAE、RMSE、bias、medAE 单位均为 µg/L。bias 为预测减观测，logRMSE 基于自然对数差。
- [逐个删除](us_leave_one_out.csv) 是单点影响分析，dMAE = MAE(Q) − MAE(QS)，正值表示联合改善。它不构成交叉验证准确率或独立误差区间。[季节控制及异常配对](us_sensitivity.csv) 中 sin、cos 为月份第一谐波。consistent_UF 只保留 U≥F。
- [流量参数扩展](us_alt_00060.csv) 中 42 行使用不同流量参数，仅在独立扩展检验中使用。不要把它当作瞬时流量主表的无条件补值。[日均流量覆盖](us_daily_coverage.csv) 为 Deer Lodge 的独立采样频率对照。

## 香港与珠江口

- [按站汇总](hk_sites.csv) 列出至少有一次 Q、SS 为正且铜有报告的 62 站。included 标记通过筛选的 48 站。Q、S、QS 表示仅 Q、仅 SS 和联合。nll 为每个样本平均负对数似然，密度在 ln C 上计算。gain 为 Q 减 QS。各站分别拟合，比较同一站同一批测试样本。elasticity 是对相应变量取自然对数后的斜率，已还原训练标准化。
- [逐样本测试](hk_holdout.csv) 中 cu_ugL_lt 非空表示只知上界，不能将这个数当作浓度。median 表示模型条件中位数。[季节敏感性](hk_season.csv) 和 [逐年逐站](hk_year_site.csv) 用于检查增益是否受季节和测试年份影响。[年份重采样](hk_year_resampling.csv) 枚举 5⁵ 种有放回年份排序，每次跨站同步取年并按站内样本数加权，然后取站点中位数。固定拟合参数，不等同于完整预测区间。
- [三站前期雨量](hk_rain_check.csv) 只比较前 3 个完整日的雨量齐全的同批记录，R 代表 ln(1+雨量毫米数)。结果四列均为平均负对数似然，越小越好。仅用最近选定站点的点雨量，没有推定汇水区面雨量。
- [珠江口原表提取](../03_data/atlas/processed/pearl_2017.csv) 及 [分配比敏感性](../03_data/atlas/processed/pearl_ratios.csv) 由资料库脚本生成。Rreact 是提取态对滤液浓度的比值，不是热力学平衡常数。

## 日内边界与一维数值实验

[图 4](figures/boundary.svg) 采用两条人为设定的流量曲线，脚本 [figures.py](../04_code/figures.py) 从单位换算开始检查两者的水量与输入负荷。下列一维实验独立使用实测流量。

[实测窗口](event_measured.csv) 为两站当地钟 15 分钟左端点记录。DL 指 Deer Lodge，GA 指 Garrison。只有 DL_Q 进入[一维模型](../04_code/transport.py)。[各工况汇总](transport_check.csv) 与 [逐步结果](transport_series.csv) 以独立假想铜脉冲为对象。输出浓度为该 15 分钟窗的通量与体积之商，库存为窗末值。F_out 表示模拟水相，不保证等于某种具体滤膜读数。

|字段或工况|定义|
|---|---|
|n、dt、area、depth、disp|网格数、内部步长 s、断面积 m²、水深 m、纵向弥散 m²/s|
|ws、kr、kd、koff|沉速 m/s、床回输系数 s⁻¹、分配系数 m³/kg、解吸速率 s⁻¹|
|passive、settling、base|不交换、开交换及沉降但关闭回输、交换沉降和回输全开|
|dailyQ、dailyQ_no_resusp|日历块平滑流量，分别开关回输。末日仅 9 小时|
|slow/fast_exchange、low/high_Kd、fast_settle|以基准为中心分别改变一个参数，不代表当地置信限|
|small/large_area、coarse、fine、finer|改变面积或网格，程序按稳定性调整子步长|
|analytic|恒流、无弥散、保守输移，用质心和总量检验|
|exported、water、bed|窗口末累计出口量、悬浮与溶解合计、床存，均为 kg|
|peak_h、centroid_h|出口浓度最大值对应的首个窗末时刻、以出口质量加权的窗中心时刻|
|max_abs_err_kg、max_abs_sederr_kg|全过程金属和泥沙收支残差绝对值的最大值|

计算中采用分步法。先推进有限体积通量，再冻结 SSC 对可逆分配求解析子步。设 a = Kd S，净吸附增量为 (aCᵈ−Cᵖ)[1−exp(−kdes(1+a)Δt)]/(1+a)。沉降与回输均按原库存乘对应的有界指数分数，同步交换颗粒和其携带的金属，未设初始污染床。自定义算例未求完整动量方程，也未调用 TELEMAC 或 FVCOM。独立第三方测试输出在 [02_models/checks/results](../02_models/checks/results/)。

