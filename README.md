# study-notes-kit

[![许可](https://img.shields.io/badge/许可-CC_BY--NC--SA_4.0-lightgrey.svg)](LICENSE)

学习笔记工具包，核心是把 Markdown 总结、实验报告排成 PDF：一份公共核心，每门课一套版式。

课件插图与文字的抽取工具、SMILES 画结构式工具、VS Code 预览补丁也在仓库里，见「读课件」「课件插图」「SMILES 画结构式」「VS Code 预览」四节。

写法正本见《总结规范》与《实验报告规范》。

## 用词与各科仓库目录

| 词 | 指什么 |
|---|---|
| 总结 | 我们自己写的课程复习总结（Markdown 与讲解版／速查版 PDF） |
| 实验报告 | 我们自己写的实验报告（Markdown 与 PDF） |
| 课件 | 老师发的课件、教师资料 |
| 参考资料 | 教材、题库、往年卷、学长学姐报告样板／模板等外部参考材料 |
| 样卷 | 自己出的、留给学弟学妹的样卷（独立顶层目录） |

各科仓库根目录只放：`总结/`、`实验报告/`、`辅助文档/`、`参考资料/`、`成品PDF/`（所有生成 PDF，含实验报告，不入库）、`课件/`（若有，本地）、`样卷/`（若有）、README、LICENSE、THIRD-PARTY 与各自规范。`项目进度总览.md`、`_tmp/`、`私用/` 是本地工作文档或临时目录，放根目录但不入库（写进 `.gitignore`）；`参考资料/`、`课件/`、`成品PDF/` 同样不入库。`辅助文档/` 按课程章节（如 `02 逐步聚合/`）或某次实验（如 `XRD/`）分子目录，目录内的文件不再重复写章节、实验或类型前后缀。

| 层 | 管什么 | 在哪 |
|---|---|---|
| 核心 | 解析 Markdown、渲染编号与色块、调 KaTeX、Edge 无头导出 | `md2pdf.py`、`katex/render.js` |
| 版式 | 字体字号、页边距、表格与色块样式、条目怎么编号、要不要答题留白 | `profiles/<名字>.toml` + 同名 `.css` |
| 共用骨架 | 各版式共用的排版基元（编号条目、列表、独立公式） | `css/base.css` |

这是工具仓库，不带任何一科的资料；资料在各自的目录或仓库里，只引用这里的命令。

## 安装

见 [setup.md](setup.md)。最短路径（不装 KaTeX 第一次运行会报「KaTeX 没装」）：

```powershell
cd katex
npm i katex
cd ..
```

还需要 Python 3.11+、Node、Edge。

## 用法

讲课版（正文 + 讲解 + 穿插练习）：

```powershell
python md2pdf.py "D:\.学习资料\仪器分析\色谱\色谱部分 总结.md" "D:\.学习资料\仪器分析\成品PDF\色谱部分 讲解版.pdf" --profile summary
```

速查版（只留正文，去掉讲解块、练习块和星标节）：

```powershell
python md2pdf.py "D:\.学习资料\仪器分析\色谱\色谱部分 总结.md" "D:\.学习资料\仪器分析\成品PDF\色谱部分 速查版.pdf" --profile summary --quick
```

带目录页码（需安装 [PyMuPDF](setup.md)；先渲染定位页码，回写 md 的目录，再出成品）：

```powershell
python toc.py "D:\.学习资料\仪器分析\色谱\色谱部分 总结.md" "D:\.学习资料\仪器分析\成品PDF\色谱部分 讲解版.pdf" --profile summary
```

两个路径都写绝对路径。公式默认用仓库 `katex\` 下的 KaTeX（先照「安装」装一次）；想用别处已装好的，加 `--katex <目录>`。

## 版式

| 版式 | 用途 | 特点 |
|---|---|---|
| `summary` | 仪器分析、物化、高分子这类课程总结 | 12pt、行距 1.55；章另起一页并居中；页脚页码；讲解块米黄、练习块淡蓝；表格只有横线；静态目录条 |
| `worksheet` | 高一化学家教卷（练习卷、教师版） | 13pt、行距 1.6；无页脚页码；表格整宽左对齐；`<!-- 空 N -->` 答题留白 |
| `labreport` | 物化等实验报告（参照有机化学实验报告版式） | A4；上下边距 25.4mm、左右 31.7mm；宋体＋Times New Roman 10.5pt、行距 1.48；标题 16pt 黑体加粗居中，日期行右对齐（华文楷体）；公式西文 Times New Roman；一级标题黑体加粗 12pt；三线表满版心（顶底 1.5pt、表头下 0.75pt），表题居中，图注 10.5pt；页脚居中页码 9pt |

版式配置项（TOML）：

| 键 | 取值 | 说明 |
|---|---|---|
| `name` | 字符串 | 显示名 |
| `css` | 文件名 | 相对 `profiles/` 的样式表 |
| `blank` | 真/假 | 答题留白 `<!-- 空 1/2/3 -->`，加 `end` 去掉虚线 |
| `fit_tables` | 真/假 | 按内容收窄表格；`summary` 开启，`labreport` 关闭 |

## 加一门新科目

1. 抄一份最接近的版式：`profiles/summary.toml` 与 `profiles/summary.css` 改成 `<科目>.toml`、`<科目>.css`。
2. 只改版式要变的部分：字号、行距、页边距、标题与表格样式；条目、色块、目录的结构别动，那些在核心和 `css/base.css` 里。
3. TOML 里 `css` 指向新样式表，`blank` 按这份资料的实际写法定。
4. 核心不动。要加新的 Markdown 记号，改 `md2pdf.py`，各版式一起受益。

## 支持的写法

| 写法 | 效果 |
|---|---|
| `## 第 N 章 …`、`## 专题 …` | 二级标题；以「第 N 章」或「专题」开头时另起一页、居中（专题按章排版） |
| `### 一、…` | 三级标题，不另起页 |
| `### 一、…*`、`## …*` | 标题末尾带 `*`：标题照常显示星号；总结里只在讲解版保留，`--quick` 时整节删去并自动把余下 `###` 节重新编号；实验报告用 `--submit` 时整节删去但不重新编号 |
| `1. ` / `（1）` / `①` | 三级编号，依次缩进，条目下的段落、表格、图跟着缩进 |
| `**粗**`、`==红==`、`++蓝++`、行内代码 | 黑体强调（黑字、不换字号）、红字、蓝字（题号：穿插练习、作业，及穿插练习题答案标题）、等宽 |
| `<!-- 讲解 -->` … `<!-- /讲解 -->` | 米黄色块，左上角标「讲解」 |
| `<!-- 练习 -->` … `<!-- /练习 -->` | 淡蓝色块；块内 `---` 分题，每题各自成框 |
| `<!-- break -->` | 强制换页 |
| `<!-- TOC -->` … `<!-- /TOC -->` | 静态目录条；里面是「标题 \| 页」表，页码由 `toc.py` 重写 |
| `<!-- include 文件.md -->` | 把另一份 md 原样展开在这里 |
| `<!-- 空 1/2/3 -->` | 答题留白（`blank = true` 的版式） |
| `![说明](../辅助文档/<章节>/x.png){60%}` | 图，相对 md 所在目录，宽度为版心的 60% |
| `$…$`、`$$…$$` | 公式，KaTeX 渲染；所有版式默认载入 mhchem，`$\ce{…}$` 写化学式与反应方程式，`$\eq{…}$` 写等号上条件 |

独立公式超出当前版心时，`summary` 版式会让 KaTeX 在顶层的运算符、关系符分段处自动折行，不缩小字号。
行内公式自动按 `\displaystyle` 排版，`$...$` 里的分式、根式、求和不用写成线性式也不会被压小；想保留紧凑写法时在公式开头写 `\textstyle`。

## 开关

| 开关 | 作用 |
|---|---|
| `--quick` | 讲解块、练习块、星标节一起去掉（速查版） |
| `--submit` | 去掉所有标题末尾带 `*` 的整节（到同级或更高级标题前），不重新编号；用于实验报告从完整版出提交版（学习通提交只留七～九节） |
| `--katex DIR` | 指定 KaTeX 安装目录 |
| `--edge EXE` | 指定 msedge.exe |

## 仓库里有什么

```
md2pdf.py            核心
toc.py               目录页码
pdftext.py           抽 PDF 正文
pdfheads.py          逐页首行（看课件节标题）
vscode_md_patch.py   VS Code 预览补丁（nettrash.md-vscode 1.7.0）
css/base.css         共用骨架
profiles/            版式：summary、worksheet、labreport 各一套 toml + css
katex/render.js      公式渲染（node，默认载入 mhchem）
katex/package.json   依赖清单，node_modules 不入库
figures/             插图工具：render.ps1 渲染页、crop.py 裁图、checkedge.py 查贴边、smiles_to_img.py 画键线式、origin_style.py 实验报告 Origin 风格
setup.md             环境与安装
tests/               核心解析与补丁脚本的单元测试
总结规范.md           总结的写法与结构
实验报告规范.md       实验报告的版式、Markdown 写法与数据处理
样例-色谱第14章.md    写法样例（作者重写，主锚）
样例-电化学第11章.md  写法样例（钴蓝按规范写，补充）
```

## 读课件

| 步骤 | 命令 |
|---|---|
| 抽正文 | `python pdftext.py <pdf> <起页> <止页> [每页字数]` |
| 逐页首行 | `python pdfheads.py <pdf>` |

依赖 `pymupdf`（`pip install pymupdf`）。课件里的公式多是图片，抽出来只剩零散符号，公式部分仍要看图。

## 课件插图

| 步骤 | 命令 |
|---|---|
| 渲染课件页成 PNG | `powershell.exe -ExecutionPolicy Bypass -File figures\render.ps1 -Pdf <绝对路径> -OutDir <绝对路径> -Pages 12,15 -Width 1500` |
| 按比例裁图 | `python figures\crop.py page.png out.png x0 y0 x1 y1`（0–1 比例） |
| 查有没有裁掉内容 | `python figures\checkedge.py <图或目录>`，只出候选，要人眼确认 |

`render.ps1` 用 Windows 自带的 `Windows.Data.Pdf`，路径必须是全反斜杠的绝对路径。

## SMILES 画结构式

常见小分子的键线式可以用 RDKit 直接生成 SVG（矢量，推荐）或 PNG，再按 `![说明](../辅助文档/<章节>/xxx.svg){60%}` 插入笔记。复杂反应式、机理图和带颜色的多步路线仍用 ChemDraw 画好导出。

```powershell
pip install rdkit
python figures\smiles_to_img.py "O=C(O)c1ccc(C(=O)O)cc1" "D:\.学习资料\高分子化学\辅助文档\02 逐步聚合\对苯二甲酸.svg"
python figures\smiles_to_img.py "O=C1CCCCCN1" "辅助文档\02 逐步聚合\己内酰胺.png" --width 360 --height 260
```

输出扩展名决定格式（`.svg` 或 `.png`）；`--width`、`--height` 调整画布大小，默认 320×240。RDKit 只在用这个脚本时需要，见 [setup.md](setup.md)。

## 实验报告作图风格

实验报告的 Matplotlib 图可用 `figures\origin_style.py` 的统一 Origin 风格：Times New Roman／STIXGeneral／SimSun 字体回退、无图内标题、刻度朝内、四边框、无网格、空心圆数据点、黑框图例。它只提供样式，不含实验数据：

```python
import sys
sys.path.insert(0, r"D:\.学习资料\笔记工具包\figures")
from origin_style import new_figure, savefig

fig, ax = new_figure((8.2, 5.4))
ax.scatter(x, y, facecolors="white", edgecolors="#1f4e79", label="实验数据")
ax.set_xlabel("浓度 𝑐 / (mmol·L⁻¹)")
ax.set_ylabel("电导率 𝜅 / (mS·cm⁻¹)")
ax.legend(loc="upper left")
savefig(fig, r"辅助文档\实验名\浓度-电导率图.png")
```

图中的物理量符号斜体、单位正体；坐标轴标签用纯文本 + Unicode 数学斜体，不要把中文和 `$...$` 混写；图例名称正体。完整规则见 [实验报告规范.md](实验报告规范.md) 四.4。

## VS Code 预览

VS Code 的 Markdown 预览里要显示讲解／练习色块，先安装第三方扩展 `nettrash.md-vscode` 1.7.0（显示名 md，MIT，见 [THIRD-PARTY.md](THIRD-PARTY.md)），再运行补丁脚本：

```powershell
python vscode_md_patch.py --check
python vscode_md_patch.py --apply
```

`--apply` 默认，`--check` 只检查，`--revert` 还原原版；重载 VS Code 窗口后生效。扩展升级会覆盖补丁，升级后重跑 `--apply`；旧版补丁重跑 `--apply` 会更新为保持源码行数、修复并排滚动同步的新版。扩展装在非默认目录用 `--ext-dir <目录>`；原文件备份在 `~\.study-notes-kit\vscode-md-backup\nettrash.md-vscode-1.7.0\`。细节见 [setup.md](setup.md)。

## 测试

```powershell
python -m unittest discover tests
```

不需要 Node 和 Edge，只测解析与补丁脚本：编号、讲解/练习块、星标节重编号、速查版删块、答题留白、行内标记与公式样式、专题分页、目录行、VS Code 补丁。

## 现状

仪器分析已改用这里的核心出 PDF：4 份总结的讲解版、速查版都走 `toc.py --profile summary`，旧的 `仪器分析\tools\` 已撤掉，裁图三件挪进 `figures/`。家教从下一份材料起用 `--profile worksheet`，源文件按 `1. ` 写；12-10 及以前的 `1)` 存档不重出，`家教\tools\md2pdf.py` 只留给这些旧存档。`~\.claude\石绿\tools\pdf\md2pdf.py` 那份旧共享副本已废弃，不再维护。

## 授权｜License

| 范围 | 许可 |
|---|---|
| 代码：`md2pdf.py`、`toc.py`、`pdftext.py`、`pdfheads.py`、`vscode_md_patch.py`、`tests/`、`figures/`、`katex/render.js`、`katex/package*.json`、`css/`、`profiles/` | [MIT](LICENSE-code) |
| 文档与样例：`README.md`、`setup.md`、`总结规范.md`、`实验报告规范.md`、`样例-色谱第14章.md`、`样例-电化学第11章.md`、`THIRD-PARTY.md` | [CC BY-NC-SA 4.0](LICENSE)（署名—非商业性使用—相同方式共享） |
| 第三方内容：KaTeX、nettrash.md-vscode、样例里引用的课件插图 | 各自原始许可，见 [THIRD-PARTY.md](THIRD-PARTY.md) |

复制或改编本仓库的文档时，按 CC BY-NC-SA 4.0 要署名、附协议链接、标明是否修改，并以相同协议发布改编版。
