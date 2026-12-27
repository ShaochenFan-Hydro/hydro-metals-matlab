# 在 MATLAB 中查看数据与模型

下载分享包即可使用 [start_here.m](start_here.m) 和 [fvcom_river_demo.m](fvcom_river_demo.m)。完整模型用 [获取说明](RESTORE.md) 中的命令下载到本目录，命令从项目根目录执行。大模型路径在按需获取后出现。原始包版本见 [清单](models.lock.json)。

随包收录 [SWAT-HM 的 MATLAB 代码](bundled/SWAT-HM/code/matlab/) 与 [作者许可](bundled/SWAT-HM/licence)，来源为 [Zhou 的固定版本](https://github.com/LyntonZhou/SWAT-HM-pre-post-processing/tree/00c386b95ed10d7b57cc788b911c5d98fd1d4fb8)。[河流示例与依赖函数](bundled/fvcom-toolbox/) 来自 [fvcom-toolbox](https://github.com/pwcazenave/fvcom-toolbox/tree/3ac27449ee29f039085183d4473547ccfcd0ebd8)，保留 [MIT 许可](bundled/fvcom-toolbox/COPYING)。两处均为上游原文。FVCOM 主程序另有协议，包内未附其源码。

## 先打开 MATLAB

将当前文件夹切到解压后的 `08_matlab`，使用有效的 MATLAB 许可。建议 R2023a。请勿把整棵目录加入搜索路径，会混入同名函数和多个 startup.m。下面的入口均供手动执行，未做 MATLAB 运行验收。

~~~matlab
stats = start_here();
~~~

[start_here.m](start_here.m) 使用基础 MATLAB 读取 [276 组采样记录](../10_pilot/sensors/paired.csv) 和[留出期预测](../10_pilot/sensors/predictions.csv)，按站号与采样活动编号检查配对。此入口仅做过静态核查，尚未通过 MATLAB 实机验收。无需下载模型或修改搜索路径。

- 左图和 `stats.flowTest` 汇总 2021–24 水年四站 114 组流量测试样本，比较流量 Q、实验室悬沙浓度 SSC 和二者联合输入。
- 右图和 `stats.sensorTest` 比较其中同时有固定站浊度 T 的两站 35 组，Deer Lodge 16 组、Garrison 19 组，实际覆盖 2022–24 水年。模型在有浊度的训练子集重新拟合，各列使用同一批测试样本。两张表的组数有重叠，不能相加。

图表给出全水样铜浓度的平均绝对误差 MAE（µg/L），越小越好。入口筛选最近时刻配对的 `nearest` 和目标 `U`，用现成预测值重新计算 MAE，不重新训练模型或执行输移模拟。

## 按研究问题选择入口

|想研究的问题|获取组名与打开位置|MATLAB 可以做什么|
|---|---|---|
|SWAT 流域镉污染|swat-hm · availability/SWAT-HM/code/matlab|26 个脚本处理输入输出。计算依赖作者的 SWAT2012HM.exe，仓库没有 HM 内核 Fortran 源码|
|参数敏感性与原版 SWAT|swat-sa · availability/SWAT-HM-SA 和 swat2012 · availability/SWAT2012-base|SA_initialization.m 与 hml.m 留有上游合并冲突，IPEATmain.m 会清理配置的输出。先读代码。标准 SWAT2012 缺少该 HM 扩展|
|陆面径流和产沙|swatplus · swatplus/source/refdata/Ames_sub1|从 MATLAB 调用 62.0.1 Windows 程序。该算例用于 HRU 输出测试|
|河口河流边界|fvcom-tools · fvcom/fvcom-toolbox 与 fvcom/matFVCOM|生成 NetCDF、读写与绘图。两套工具按需单独使用|
|河口三维求解|fvcom · fvcom/FVCOM/src|5.0.1 为独立的 Fortran 主程序。可看 mod_dye.F、mod_wqm.F、mod_sed_cstms.F。需编译环境和 NetCDF。被动染料不能替代金属分相模型|
|金属吸附和水化学|phreeqc · phreeqc/PhreeqcMatlab|使用 IPhreeqc 接口。PHREEQC 3.8.6 的原始锌吸附示例在 phreeqc/phreeqc3/examples/ex8，另依赖同目录 Zn1e_7、Zn1e_4|
|河流水沙和两相交换|telemac · telemac/telemac-v9.1.2|WAQTEL、GAIA 和二维、三维 MICROPOL 示例。读已有官方参考文件无需编译，数值求解需要 Fortran 工具链|
|水动力与水质联算|delft3d · deltares/Delft3D 和 quickplot · deltares/QUICKPLOT|在 QUICKPLOT/src/delft3d_matlab 下输入 d3d_qp。计算内核另行构建。看 src/engines_gpl/waq/waq_process 下的 partmp.f90 和 sedhm.f90|
|WASP 8|[EPA 下载页](https://www.epa.gov/hydrowq/wasp8-download)|本次仅核实到安装包，未收录未能确认的求解器源码|

## 河流边界示例

~~~matlab
nc = fvcom_river_demo();
ncdisp(nc)
~~~

[fvcom_river_demo.m](fvcom_river_demo.m) 调用工具箱的时间转换和写入函数，沿用作者的合成流量与三组分泥沙示例。原版附加变量函数用第一维推断时间长度，单河流数据可能方向不一致。这个入口按写入的维度追加泥沙并回读流量，文件保存在 runs 下，每次单独命名。只生成边界，不调用 FVCOM 主程序。

## 流域镉示例与 SWAT+

先获取完整作者案例。在 08_matlab 中运行以下第一行即可生成副本。SWAT-HM 约有 2.5 万个文件，复制需要时间。准备函数不会启动求解器。

~~~matlab
caseDir = prepare_swat_case('SWAT-HM');
edit(fullfile(fileparts(caseDir),'HMInputsPreparation_LOCAL.m'))
~~~

[prepare_swat_case.m](prepare_swat_case.m) 仅在副本中把作者写死的两个 D 盘路径改为相对脚本定位的工作簿和 TxtInOut。作者已给出输入文件，首次使用可跳过预处理。预处理脚本有 clear，默认会覆盖副本中的 metal.dat、HRU 与河段输入。原包自带 fin.fin，outhml.rch 只有表头，判断是否成功要看本次日志、日期、有效输出行和质量平衡。

如信任并准备调用外部程序，在 Windows 的 MATLAB 中手动执行下列代码。运行前确认当前文件夹为 08_matlab。若运行了带 clear 的预处理，先将 caseDir 重新指向对应工作副本。

~~~matlab
original = pwd;
cd(caseDir)
[status,logText] = system('SWAT2012HM.exe < NUL');
cd(original)
disp(status)
disp(logText)
~~~

独立的 SWAT+ 测试使用 `caseDir = prepare_swat_case('SWAT+');`，把命令中的文件名换为 `swatplus-62.0.1-gnu-win_amd64-Rel.exe`。两套输入不可互换。

## PHREEQC 与 TELEMAC

Windows 下 PhreeqcMatlab 依赖 Visual C++ 运行库和 MATLAB 可用的 C/C++ 编译器。已配置后，从 08_matlab 起步。作者 startup 会添加路径并检查依赖，缺件时可能联网。下方先验证接口，示例文件与锌吸附试验不同。

~~~matlab
base = pwd;
cd(fullfile(base,'phreeqc','PhreeqcMatlab'))
startup
cd(fullfile(base,'phreeqc','PhreeqcMatlab','examples','IPhreeqc'))
IPhreeqc_test
cd(base)
~~~

读取 TELEMAC 二维吸附参考文件也从 08_matlab 起步。

~~~matlab
base = pwd;
cd(fullfile(base,'telemac','matlab_reader'))
file = fullfile(base,'telemac','telemac-v9.1.2','examples','waqtel', ...
    'waq2d_micropol','f2d_waq2d_micropol_sed_sorp.slf');
F = telemac('open',file);
disp({F.Var.Name})
cd(base)
~~~

[MATLAB 原文件目录索引](matlab_files.csv)按恢复后的相对路径列出 1,964 个上游 .m 文件，包括工具、私有函数、测试及第三方依赖。数量包含工具间重复文件，不能作为独立可运行模型数。
