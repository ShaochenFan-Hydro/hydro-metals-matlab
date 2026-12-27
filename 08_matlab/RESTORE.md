# 按需获取原模型

在 Windows 上将项目解压到短路径，例如 `C:\hydro`。在包含 `08_matlab` 的项目根目录打开 PowerShell。需要 Python 3.10 或更新版本和互联网连接，建议先装项目依赖中的 requests。缺少此包时使用 Python 标准库，若报证书错误，请检查本机时间、证书及 Python 环境，不要关闭校验。若本机命令为 `py`，可用 `py -3` 代替 `python`。

~~~powershell
python -m pip install requests
python 08_matlab/fetch_models.py --list
python 08_matlab/fetch_models.py swat-hm fvcom-tools
~~~

先安装 HTTPS 下载依赖，第二条列出选项，第三条下载镉示例和两套 FVCOM 工具箱。可将最后的组名换成下表任意组合。第一次使用建议只取所需组。

| 组名 | 解压到 08_matlab 下的目录 | 内含材料 |
| --- | --- | --- |
| swat-hm | availability/SWAT-HM | 作者的镉输入、26 个 MATLAB 脚本及 SWAT2012HM.exe。仓库没有 HM 内核的 Fortran 源码 |
| swat-sa | availability/SWAT-HM-SA | 敏感性分析代码。上游版本部分脚本有合并冲突和作者本地路径 |
| swat2012 | availability/SWAT2012-base | 标准 SWAT2012 源码，不能替代 HM 内核 |
| swatplus | swatplus/source 和 bin | 62.0.1 源码、Ames_sub1 案例与 Windows x64 程序 |
| fvcom-tools | fvcom/fvcom-toolbox 和 matFVCOM | 两套独立 MATLAB 工具箱 |
| fvcom | fvcom/FVCOM 和 upstream_libs | 5.0.1 主程序和 12 份历史依赖源码。需本人同意协议 |
| phreeqc | phreeqc | PHREEQC、IPhreeqc、IPhreeqcCOM、PhreeqcRM 3.8.6，PhreeqcMatlab、FVTool 以及 Windows DLL 和导入库 |
| telemac | telemac/telemac-v9.1.2 和 matlab_reader | 完整 sources、构建文件、二维与三维 MICROPOL 算例和 QUICKPLOT 的 SERAFIN 读取函数。未含其余算例、全部文档及可选插件 |
| delft3d | deltares/Delft3D | Deltares 仓库含 D-Water Quality 源码和示例 |
| quickplot | deltares/QUICKPLOT | MATLAB 图形和文件读取工具 |

## 获取全部组

~~~powershell
python 08_matlab/fetch_models.py all
~~~

这条命令跳过 FVCOM 主程序与其附带的历史依赖。每位接收 FVCOM 源码的人都需要自行阅读[固定版本协议](https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/LICENSE.md)，其中包括非商业学术研究、社区参与和验证测试发表前告知等条款。**仅在本人接受协议后**，再执行下面的命令。

~~~powershell
python 08_matlab/fetch_models.py fvcom --accept-fvcom-license
~~~

各组均从对应上游获取，请遵循各自许可。SWAT-HM 等仓库带有二进制文件，获取脚本只下载和解压，不会运行模型、调用 MATLAB、安装程序或改动注册表。完整还原有五万多个文件，建议至少留 4 GB 空间用于缓存和解压，另为工作副本预留空间。请勿将整个目录一次性加入 MATLAB 搜索路径。

## 校验与恢复

[版本清单](models.lock.json)包含 39 个来源。GitHub 固定到提交或发行版，TELEMAC 固定到版本标签并核对归档中的提交号。单个文件和发布版二进制按 SHA-256 核验。源码 ZIP 包若因分支名、标签或打包格式改变而与原归档字节不同，仍须匹配提交、文件清单统计和逐文件内容计算的总摘要。算法见 [verify 函数](fetch_models.py)。

校验成功的原包缓存到 `08_matlab/.model-cache`。网络中断可用同一命令重试，脚本会复用已通过校验的缓存。已有文件内容不一致时，脚本保留本地改动并报告该组未完成。请先备份相关文件，再在全新解压的项目中恢复。校验失败时请核对版本和源站，避免跳过校验。
