# 从流域产流到河口金属输移的模型选型与复现

资料核查于 2026-12-27。以下三个算例彼此独立。SWAT+ 用于检验产流、泥沙输出读取，TELEMAC 用于检查官方参考解中的相间转移，PHREEQC 用于演示吸附的水化学约束。三者没有共用地理边界，也没有拼成一条实河预测序列。

## 1　按研究问题选择模型

| 要回答的问题 | 优先工具 | 上游输入与下游交付 | 什么时候值得增加复杂度 |
|---|---|---|---|
| 一场雨动员多少水和泥沙 | SWAT+ 62.0.1，实测流量作独立基线 | 降水、气温、地形、土壤、土地管理、排放 → 出口或支流节点的水量和泥沙质量 | 先独立检验流量与悬沙，再估算金属源强。用日径流预测作对照时，不能拿次日流量直接代替暴雨小时边界 |
| 一维河段的峰时与负荷能否解释 | 守恒的一维平流弥散模型，加入底床库 | 上下游流量、水位、断面、混合长度及各相负荷 → 下游突破曲线、事件积分负荷、床库存 | 横向浓度差或回水区造成持续系统偏差时进入二维 |
| 支流汇入、弯道或漫滩改变颗粒滞留吗 | TELEMAC-2D + WAQTEL/MICROPOL | 水深、平面速度、床面切应力和初始相态 → 水相、悬沙相、底床相 | 单一细颗粒、床高近似不变时先用原生方案。需要多粒级、冲淤改变水深时评估 GAIA 加自定义金属交换 |
| 河口盐楔或近底回流改变净通量吗 | TELEMAC-3D + WAQTEL，或已有当地网格的 FVCOM | 潮位、盐温剖面、河流、风、海侧示踪边界 → 分层流速、盐度、输移和水龄 | 先过潮位、流速、盐度及悬沙检验。FVCOM 可作为三维动力内核，金属反应另接并核算 |
| 固定分配系数能否跨水化学条件使用 | PHREEQC 批次梯度或 PhreeqcRM 反应接口 | 水化学组成、氧化物质量与位点、温度 → 形态、吸附量和条件分配系数 | 水化学独立观测支持时再做逐网格耦合。只有总量时，应先检验更简单模型 |

模型来源按证据强弱分层。对应版本的源码和参数字典用于判断实现，官方算例用于核对实现与约定，案例论文用于界定已研究的情景。软件名、字段名和论文里出现过某元素，均不足以证明本地版本已能预测该元素的反应和迁移。

## 2　离线运行与材料位置

本分享版仅内置模型测试结果、版本清单和复核代码。下文的归档说明针对补齐上游文件后的目录。请在本目录执行下列命令，首次获取需要联网。复核环境为 Windows x64，CPython 3.10.11。先按项目根目录说明安装依赖，联网校验脚本用到 requests。两个二进制算例在独立临时目录中运行，结束后自动清理。重跑会更新同名结果，SWAT+ 日志会带本机运行时间。

~~~powershell
python verify_sources.py --fetch
python checks/swat_hru.py
python checks/waqtel_reference.py
python checks/phreeqc_zinc.py
~~~

- [sources.lock.json](sources.lock.json) 记录 15 个上游文件的原始地址、版本、提交（有则记录）、字节数和 SHA-256。上述校验检查 SHA-256、ZIP CRC、源码包根目录提交标识、LFS 占位符及许可副本。缺件可用 `python verify_sources.py --fetch` 仅补缺。上游重新压缩造成散列变化时会停止，应先核实文件内容和版本。
- [SWATplus](SWATplus/) 为完整 GitHub 源码快照、官方 Windows GNU x64 可执行压缩包和 LGPL-2.1 文本。[PHREEQC](PHREEQC/) 为完整 GitHub 源码快照、USGS 权利说明和含 IPhreeqc 的第三方 Python wheel。两个来源均保留了其原始压缩包与许可。其他平台可在独立环境安装 `phreeqc==1.1.1` 后运行 `python checks/phreeqc_zinc.py --installed`，程序检查引擎版本，未跨平台测试。
- [TELEMAC](TELEMAC/) 包含 2D、3D、GAIA、WAQTEL 四个源目录、两个含网格和参考结果的 MICROPOL 示例目录，另含手册、构建说明与 GPLv3。每个 ZIP 对应一个上游子目录，缺少公共库和构建树，不能直接独立编译。完整源码获取见第 4 节。
- FVCOM 保留固定提交链接和手动获取步骤，适用条款见第 5 节。没有代用户签署许可、注册或再分发其源程序。
- [checks/results](checks/results/) 存放两次实际模型运行所需的数值摘要、输出及一组参考文件复核。没有本地编译上述大型 Fortran 工程，也没有在真实流域率定这些软件。

## 3　SWAT+ 62.0.1 的能力边界

依据 [GitHub 源码提交 6f51536](https://github.com/swat-model/swatplus/tree/6f515368525e7d84089ae0f9d33f4c9115de5679)、[官方发行页](https://github.com/swat-model/swatplus/releases/tag/62.0.1)和 [LGPL-2.1](SWATplus/LICENSE)。本地 Windows 包的 SHA-256 与发行资产的 digest 一致。解压源码后看以下文件。

| 路径与行 | 直接核实的内容 | 对研究的限制 |
|---|---|---|
| `src/constituent_mass_module.f90` 21–23、54，`src/constit_db_read.f90` 50–52 | 金属计数、名称、质量数组及读取 | 数据结构存在 |
| `src/constit_hyd_mult.f90` 29–32，`hcsout_output.f90` 46–50 | 输入量乘输送系数、输出字段 | 不能等同于溶解态和颗粒态交换 |
| [sd_channel_read.f90](https://github.com/swat-model/swatplus/blob/62.0.1/src/sd_channel_read.f90#L251-L257) 125–126、251–257 | 分配水体、底栖数组，部分初始金属映射代码被注释 | 本次追踪未确认一套可直接调用的完整水相—悬沙—床相金属动力学，不能据此推断所有分支均不支持 |
| `src/sq_surfst.f90` 46–49，`src/hru_control.f90` 740、755、881 | 日步长下 `surfq(j)` 进入暂存，`qday` 从暂存中释放，分别输出为 `surq_cont` 和 `surq_gen`。`sedyld` 除以 HRU 面积 | 本版日模式 `surq_cont` 为滞后处理前、`surq_gen` 为滞后处理后。二者有重叠，不可相加。坡面输出单位 mm 和 t/ha，不能当断面 Q 和 SSC |
| `src/sd_channel_module.f90` 258–263、308–313、345–350 | 河道输出 `flo_out` 为 m³/s，`sed_out` 为时段泥沙吨数 | 应使用有真实河网衔接的日输出，并核查时段及粒级口径 |

**已跑的输入及结果。** [脚本](checks/swat_hru.py) 以源包 `refdata/Ames_sub1` 为基础，排除已有输出及完成标志，模拟期改为 1975–1979 年，开启 HRU 逐日泥沙输出并关闭无关的碳、营养及植物表。检查退出码和新生成的 `success.fin`，按日期及 HRU 匹配水和沙，仅提取第 5 年的 HRU 1。[逐日数据](checks/results/swat_hru1_1979.csv) 共 365 行。[日志](checks/results/swat_run.txt) 含运行信息摘录和实际配置。逐日打印值经舍入后累加，降水 960.4 mm，`surq_cont` 9.481 mm，`surq_gen` 9.478 mm，泥沙 0.027 t/ha。关闭额外输出前后 CSV 散列相同。该测试有 12 个 HRU，`object.cnt` 中河道数为零，气象输入也含生成变量。这里没有实测出口流量、金属和研究区校准信息。

**自行编译。** 在解压的 SWAT+ 源码根目录，安装 CMake ≥3.22、GNU Fortran、构建工具及可选 Python 3，执行以下命令。CMake 中的测试目录变量指向 `data`，该快照的 Ames 输入在 `refdata`，因此上面的 Python 脚本直接从实际位置获取。水文正式模拟须另备含 `file.cio` 的项目输入并在该目录调用生成的可执行文件。

~~~bash
cmake -S . -B build -DTAG=62.0.1 -DCMAKE_Fortran_COMPILER=gfortran -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 4
~~~

## 4　TELEMAC v9.1.2 的原生金属过程

[官方仓库固定提交 8546cd5](https://gitlab.pam-retd.fr/otm/telemac-mascaret/-/tree/8546cd55332509d967ca15b08670eca802f3356d)、[WAQTEL 介绍](https://opentelemac.org/en/produit/waqtel)、[理论手册 MICROPOL Module](https://gitlab.pam-retd.fr/api/v4/projects/75/repository/files/documentation%2Fwaqtel%2Ftheory_guide%2Fwaqtel_theory_guide_9.1.pdf/raw?ref=v9.1.2&lfs=true)、[用户手册](https://gitlab.pam-retd.fr/api/v4/projects/75/repository/files/documentation%2Fwaqtel%2Fuser%2Fwaqtel_user_9.1.pdf/raw?ref=v9.1.2&lfs=true)与[版本许可](https://gitlab.pam-retd.fr/api/v4/projects/75/repository/files/LICENSE.txt/raw?ref=v9.1.2)相互对照。单步交换有五个示踪量，分别为悬沙 SS、床沙 SF、溶解金属 C、悬沙结合金属 CSS 和床沙结合金属 CSF。文档亦称最后一项 CFF。双步交换增加 CSS2、CSF2，代表另一结合状态，并非第二种粒径或第二种金属。

在二维水深 h 内，令 SS 为 kg/m³、SF 为 kg/m²、C 与 CSS 为 kg 金属/m³ 水、CSF 为 kg 金属/m² 床面。忽略源汇及输移，只考虑交换时可写为

- `D = w_s SS max(1−τ_b/τ_s,0)`，`E = e max(τ_b/τ_r−1,0)`。侵蚀须受可用床沙质量约束。分别为沉降和侵蚀通量，kg/(m²·s)。
- `J = k_des (K_d SS C − CSS)` 为水相转入悬沙相的净速率。`F = D CSS/SS − E CSF/SF` 为进入床相的净通量。分母为零时必须按物相不存在处理和审计残留质量。
- 单步、无衰变、静水深的交换子步满足 `∂(h C)/∂t = −hJ`、`∂(h CSS)/∂t = hJ−F`、`∂CSF/∂t = F`。三式相加为零。二维全方程仍需加入守恒输移项，三维使用体积与床面边界通量。

**四个容易产生数量级错误的细节**

1. [waqtel.dico](https://gitlab.pam-retd.fr/otm/telemac-mascaret/-/blob/v9.1.2/sources/waqtel/waqtel.dico#L1694) 1694–1829 中首步 `COEFFICIENT OF DISTRIBUTION` 的单位为 m³/kg，将 L/kg 数值除以 1000。第二步分配系数无量纲。`CONSTANT OF DESORPTION KINETIC` 为 s⁻¹，将 d⁻¹ 除以 86400。水样 SSC 从 mg/L 转 kg/m³ 要乘 0.001。
2. 该字典的 `EXPONENTIAL DESINTEGRATION CONSTANT` 默认 1.13×10⁻⁷ s⁻¹。稳定元素总量设置为 0。沉降是库间转移，应在床相中找回相应质量。
3. `nametrac_waqtel.F` 359–425 给不同物理维度的变量统一加上 mg/l 标签，官方示例二进制文件也如此。`calcs2d_micropol.f` 60–164 与理论方程则将床相按单位面积处理。不能仅凭表头直接填现场浓度。对接真实数据前先用已知面积、水深和初始质量的非 1 m 水深封闭试验验证读写、质量和换算，再接外部边界。
4. [GAIA](https://opentelemac.org/en/product/gaia) 的 `gaia_step.F` 120、157、179、210、216 调用推移质、侵蚀、沉积、床变和收支。MICROPOL 的 `calcs2d_micropol.f` 60–73、`calcs3d_micropols.f` 43–45、`calcs3d_micropolv.f` 61–65 自行处理切应力和水沙交换。两个官方 MICROPOL 示例均只调用 WAQTEL。本次没有找到可证明 GAIA 的多粒级场与该 MICROPOL 方案自动共享的证据。若开发接口，应指定单一泥沙求解模块，并向各金属库提供同一套 SS、SF、D、E 和床层索引，另一路停用重复冲淤，逐粒级做闭合试验。

手册明确采用均一黏性细颗粒，沉积不改变水动力，静止床不与溶解相直接吸附解吸。酸性矿山排水、高 DOC 络合、潮混絮凝和孔隙水释放需要另加机制及观测约束。[早期塞纳河铜研究](https://doi.org/10.1016/S0304-3800(99)00182-9)与 [2022 年 MICROPOL 开发论文](https://hdl.handle.net/20.500.11970/110863)有助于理解演进，不能将早期版本的案例参数直接套到现版。

**已核验的参考文件。** [脚本](checks/waqtel_reference.py) 只读取上游的单精度 SERAFIN 文件。按官方 `vnv_waq2d_micropol.py` 的试验定义，末帧 t=11,491,200 s，以文件时间为准，水深 1 m，每组 159 个节点。纯沉降时归一化 SS 的解析解为 exp(−4×10⁻⁷t)，纯吸附时 C 为 0.5+0.5exp(−5×10⁻⁷t)。最大节点绝对偏差分别为 3.34×10⁻⁵ 和 8.28×10⁻⁶。三组包含沉降与交换共同作用的案例，最大节点金属库存绝对偏差为 2.98×10⁻⁸，详见 [CSV](checks/results/waqtel_reference.csv)。这是对官方理想化末帧的独立计算，不证明整段时间序列、不同水深、干湿边界或实地精度。分析容差为解析偏差 10⁻³、库存偏差 10⁻⁵，是本项目选定的数值检查。

**搭建完整求解器。** 参考 [BUILDING.md](https://gitlab.pam-retd.fr/api/v4/projects/75/repository/files/BUILDING.md/raw?ref=v9.1.2&lfs=true)，使用带 Git LFS 的 Linux/WSL 环境，CMake ≥3.18、Python ≥3.8、GNU Fortran 与构建依赖。下面是上游方式的复跑入口，本地未编译。完成后检查 `r2d_*.slf` 与 `r3d_*.slf`、质量日志和时间戳。2D 基准与 `f2d_waq2d_micropol_sed_sorp.slf` 比较。完整仓库可能明显大于本地节选。

~~~bash
git clone --depth 1 --branch v9.1.2 https://gitlab.pam-retd.fr/otm/telemac-mascaret.git telemac
cd telemac
git rev-parse HEAD
export HOMETEL="$PWD"
export PATH="$HOMETEL/scripts/python3:$PATH"
build_telemac.py -j 4
cd "$HOMETEL/examples/waqtel/waq2d_micropol"
telemac2d.py t2d_waq2d_micropol.cas
cd "$HOMETEL/examples/waqtel/waq3d_micropol"
telemac3d.py t3d_waq3d_micropol_pol.cas
~~~

两个输入均指定 `COUPLING WITH = 'WAQTEL'`、`WATER QUALITY PROCESS = 7` 和相应的 `WAQTEL STEERING FILE`。先保留原始参数完成对照，再复制工作目录试改真实边界。

## 5　FVCOM 5.0.1 适合解决哪些问题

[仓库 README](https://github.com/FVCOM-GitHub/FVCOM/tree/3f27afed537de0eb2ab15feb5479eb8789cfd1dc) 与[同版许可](https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/LICENSE.md)同时阅读。协议提及 MIT/X，也对用途、社区参与、模型验证案例正式发表前通知及署名提出专门条件，商业用途另有许可规定。这里仅给出获取入口和源码定位，不将它作为无附加条件的 MIT 软件分发。

- [Satilla 河口应用](https://doi.org/10.1029/2007JC004328)支持其三维非结构有限体积、干湿处理和盐度模拟价值。潮沟、复杂岸线、分层和涨落潮反转是选它的合理理由。
- [make.inc](https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/src/make.inc#L342-L361) 173–180、342–361 可查 `WATER_QUALITY`、`DYE_RELEASE`、`SEDIMENT` 和 `OFFLINE_SEDIMENT`。[mod_sed_cstms.F](https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/src/mod_sed_cstms.F#L536-L584) 读取黏性与非黏性级数及底床设置。[mod_wqm.F](https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/src/mod_wqm.F#L254) 的水质状态涉及溶解氧、需氧量与营养盐等。以上开关不保证自动发生金属分配、形态转化和床水交换。
- [西沙铜扩散研究](https://doi.org/10.3390/jmse14232222)使用 DYE 作为保守示踪，作者明确限定为给定排放情景下的增量溶解铜，未包括吸附、络合、床水作用。[Chesapeake Bay FVCOM-ICM](https://www.mdpi.com/2077-1312/4/3/52)说明可耦合独立水质模型，主要针对营养盐、氧和浮游植物。两者不能用作金属反应模块已现场验证的证据。

研究人员阅读并接受相应条款后，可按以下顺序自行取得版本。在 Linux 准备 C 和 Fortran 编译器、NetCDF-C/Fortran 及所需库，按 README 配置 `src/make.inc` 的库路径、计算模块与编译器。下列步骤未在本机执行。

~~~bash
git clone https://github.com/FVCOM-GitHub/FVCOM.git
cd FVCOM
git checkout --detach 3f27afed537de0eb2ab15feb5479eb8789cfd1dc
cd src
# 配好 make.inc 后在独立的新源码树中构建
make depend
make -j 4
~~~

在独立算例目录中放置 fvcom 可执行文件，准备网格、深度、开边界、河流、气象和初始场，使用 `./fvcom -create_namelist` 生成模板，填妥 `demo_run.nml` 后执行 `./fvcom -casename=demo`。优先用仓库 README 的 Testsuite 基准，再验证海域动力和盐度。若用离线耦合，应保存面通量、层厚、体积和湿干状态，避免从稀疏时刻的节点流速推回质量通量。

## 6　PHREEQC 的适用尺度与锌试验

[USGS 例 8](https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-70.htm)、[源包 v3.8.6](https://github.com/phreeqc-dev/phreeqc3/tree/74cdaf00f90b15b7a5bbc03f405eb2f8129aacf1)、[USGS NOTICE](PHREEQC/NOTICE.TXT)和[第三方绑定 1.1.1](https://pypi.org/project/phreeqc/1.1.1/)为独立来源。绑定本身采用 MIT，底层 IPhreeqc 遵循 USGS 条款。

[运行脚本](checks/phreeqc_zinc.py) 读取源码包 `examples/ex8` 中强、弱表面位点反应、溶液及 `database/phreeqc.dat`，将原例的文件写入及绘图改为逐条件独立内存调用。每组初始水 1 kg，背景电解质约 0.1 mol/kgw NaNO₃，含水铁氧化物 0.09 g、比表面积 600 m²/g，强和弱位点分别为 5×10⁻⁶、2×10⁻⁴ mol。25 ℃ 下将 pH 从 5 调到 8，间隔 0.25。以实际水质量把各物种 mol/kgw 转成 mol，吸附分数为强弱位点结合的 Zn 量之和除以初始总 Zn。守恒检查用总水相 Zn，不能只用游离 Zn²⁺。

| 初始 Zn，mol/kgw | pH 5 | pH 6 | pH 7 | pH 8 |
|---:|---:|---:|---:|---:|
| 10⁻⁷ | 0.33% | 15.46% | 91.19% | 99.84% |
| 10⁻⁴ | 0.31% | 4.51% | 24.97% | 72.38% |

[26 组结果](checks/results/phreeqc_zinc.csv)及[数值检验](checks/results/phreeqc_check.json)来自 IPhreeqc 3.8.6-17100-x64。对照发布包 `examples/ex8.sel` 中有限位数打印的游离离子和两类表面物种，共 78 个值，最大相对差为 3.62×10⁻⁵，锌质量最大相对残差约 1.22×10⁻¹⁰，分别小于脚本容差 10⁻⁴、10⁻⁷。检查的是同一模型的输入移植与质量核算，缺少独立实验验证。指定 pH 与表面带电使溶液电荷余额可非零，CSV 保留该字段，不将其当成金属总量误差。

**可检验的含义。** 在这套特定背景电解质与有限位点下，同一 pH 的相分配随投加量改变。不能把这些分数移用于现场铜或其他颗粒。优先使用当地的溶解态和颗粒态配对样品检验固定 Kd 是否失效。若失效再结合主要离子、pH、DOC、可反应铁氧化物和粒级拟合分区或动态分配。高盐水应先验证数据库的元素覆盖、活度和表面络合参数适用性。只有在独立水化学约束充分时考虑 [PhreeqcRM](https://www.usgs.gov/publications/phreeqcrm-a-reaction-module-transport-simulators-based-geochemical-model-phreeqc) 逐单元计算；有现成水动力分段资料时还可评估 [EPA WASP8 Advanced Toxicant](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P100VBNM.txt) 的固液分配设计，这两项未本地运行。

## 7　边界数据交接与防止重复计算

| 接口 | 计算与单位 | 进入下一环节前的检查 |
|---|---|---|
| 流域 → 河道 | 每时段保留时间起止、时区、唯一汇入口、体积 V=∫Qdt、质量 M_s、M_d、M_p，分别为 m³ 和 kg；支流、点源和侧向入流分开 | 上游出口与内部汇入不能重复，地表产流深不等于河道流量。日输出重分配到小时须保证分量总和，洪峰时刻没有实测支持时作为情景 |
| 河道 → 输移 | Q 为 m³/s，SSC 为 mg/L，泥沙质量流率为 10⁻³ Q·SSC kg/s。C_d 为 µg/L 则金属流率为 10⁻⁶ Q·C_d kg/s。悬沙含量 q 为 mg/kg 时，颗粒金属流率为 10⁻⁶ q·泥沙质量流率 | 先确定总量消解和过滤口径。零流量时不以质量除零，单列暂存、排放或缺失标志 |
| 水动力 → 反应 | 每步交接带方向的面流量、体积、垂向层厚、剪切、SS、SF、侵蚀和沉降通量。反应步只处理分配及相内转化 | 同一反应只由一个模块更新。逐步核算入口−出口+外源−永久埋藏−水床总库存变化。另做时间步减半和网格收敛 |
| 河口 → 海域 | 法向朝海为正，按面、层、时段积分有符号平流及弥散通量，涨潮用海侧浓度 | 分列入海、返输、净量及潮周期库存；单点表层浓度乘日均流量不适用于盐楔或潮流反转 |

只用流量和单站总量时，源强、沉沙系数和再悬浮可相互补偿。建议先固定独立率定的水动力，依据悬沙检验泥沙参数，再利用不同流况的相态配对检验吸附。若缺少泥沙或床面观测，只能报告输移情景和参数范围。
