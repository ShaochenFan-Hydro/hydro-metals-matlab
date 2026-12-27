> **v1.0 背景资料**　本文保留当时的样本口径与页码。[查看 v2.0 结果与说明](README.md)。

# 从降雨径流到重金属迁移

[下载整个分享版 ZIP](https://github.com/ShaochenFan-Hydro/hydro-metals-matlab/releases/download/v1.0.0/hydro-metals-matlab-v1.0.0.zip) · [阅读 25 页报告](06_report/background_v1/report.pdf) · [MATLAB 入门](08_matlab/README.md) · [获取模型](08_matlab/RESTORE.md)

本项目用河流和河口实测资料研究一个问题。流量已经给定时，增加悬沙观测能在多大程度上改善铜浓度估计？报告区分了现场测量、文献证据、数值试验和下一阶段待检验的假设。

## 下载后先做什么

1. 用收到邀请的 GitHub 账号接受邀请，登录后下载 ZIP 并解压。建议放在较短的目录下，例如 Windows 的 `C:\hydro`。
2. 阅读 [PDF](06_report/background_v1/report.pdf) 或解压后打开 [离线 HTML](06_report/background_v1/report.html)。第 5–10 页介绍模型和方程，第 12–15 页给出实测分析，第 16–19 页是可复核的计算试验。
3. 在 MATLAB 中将当前文件夹切到 `08_matlab`，输入 `start_here`。这一步只读取已有数据，无需下载其他模型。可再输入 `fvcom_river_demo` 生成河流边界文件。这两个入口尚未通过 MATLAB 实机运行验证。
4. 如需 SWAT-HM 镉示例，在项目根目录下的 PowerShell 运行 `python 08_matlab/fetch_models.py swat-hm`。其他模型见[按需下载](08_matlab/RESTORE.md)。下载工具不执行第三方软件。

## 项目内容

| 目录 | 主要内容 |
| --- | --- |
| [01_literature](01_literature/README.md) | [35 条核心文献](01_literature/evidence.md)、[书目](01_literature/references.bib)和[原站全文入口](01_literature/fulltext/manifest.csv) |
| [02_models](02_models/README.md) | [原始版本及哈希](02_models/sources.lock.json)、SWAT+ 和 IPhreeqc 测试、TELEMAC 官方参考解检查及[测试结果](02_models/checks/results/) |
| [03_data](03_data/) | [美国 Clark Fork 的铜、流量与悬沙](03_data/clark/README.md)及[香港河流、珠江口与扩展数据来源](03_data/atlas/README.md) |
| [04_code](04_code/) | [离线复算](04_code/run_all.py)、数据筛选、留出期验证、[一维水沙与铜收支](04_code/transport.py)、制图与报告生成 |
| [05_results](05_results/README.md) | [美国配对样本](05_results/us_pairs.csv)、[香港站点比较](05_results/hk_sites.csv)及[数值收支](05_results/transport_check.csv) |
| [06_report](06_report/) | [可编辑正文](06_report/background_v1/report_source.txt)、HTML 和 PDF |
| [07_audit](07_audit/README.md) | [30 项数值检查](07_audit/checks.json)、[文件校验清单](07_audit/manifest.csv)及证据限制 |
| [08_matlab](08_matlab/README.md) | 三个 MATLAB 入口、作者脚本节选、[10 组工具和模型的版本清单](08_matlab/models.lock.json)与下载程序 |

## Python 复算

解压后在项目根目录执行。参考环境为 Windows x64 和 Python 3.10。已装依赖时，默认复算不需联网。建议先校验分发文件，再运行复算。复算会更新派生表、图和 HTML。

~~~powershell
python -B 04_code/manifest.py
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -X utf8 04_code/run_all.py
~~~

默认复算使用随附的三组外部模型测试摘要。如需重做外部引擎测试，在上面的环境中先执行 `python 02_models/verify_sources.py --fetch`，再用 `python -B -X utf8 04_code/run_all.py --engines`。这一步使用 Windows x64、Python 3.10 和第三方二进制程序。生成 PDF 可加 `--pdf`，需本地 Chrome 或 Edge。研究解释和断言阈值基于当前数据版本，换数据后要重新审查。

## 分享范围和出处

分享版保留科研分析与可分享输入。第 16 页使用明确标注的合成边界示例。第三方论文全文通过原站获取，大型模型源码、可执行程序和库按固定版本下载。FVCOM 主程序要求每位接收人阅读并接受[上游协议](https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/LICENSE.md)，默认跳过该主程序。

香港原始资料来自香港特别行政区政府环境保护署、香港天文台、DATA.GOV.HK 及 CSDI，原权利归政府及相关机构。美国数据和珠江口表格的来源、使用条件与处理方式详见 03_data 下的分区说明。引文、数据与第三方代码分别遵循各自权利说明。请勿将演示输出用作现场风险评价或率定结果。
