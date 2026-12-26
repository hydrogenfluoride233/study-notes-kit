# 环境

## 必需

| 项 | 用途 | 说明 |
|---|---|---|
| Python 3.11+ | 跑 `md2pdf.py`、`toc.py` | 读版式配置要 `tomllib` |
| Node.js | 调 KaTeX 把公式排成 HTML | 任意较新的 LTS 即可 |
| KaTeX 0.19 | 公式 | 在 `katex\` 下执行一次 `npm i katex`，装进 `katex\node_modules`；不入库。仓库默认用它，装好后命令不带 `--katex` |
| Edge | 无头打印 PDF | Windows 默认装在 `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`，不在默认位置用 `--edge` 指定 |
| PyMuPDF | `toc.py` 定位目录页码；`pdftext.py`、`pdfheads.py` 抽取 PDF 文字 | 用这三个脚本时必需：`python -m pip install pymupdf`；只用 `md2pdf.py` 不需要 |

`katex\render.js` 只要求所给目录下有 `node_modules\katex`（标准 KaTeX 包自带 mhchem 扩展）。不想在仓库里装，就用 `--katex` 指向已经装好的别处：

```powershell
python md2pdf.py in.md out.pdf --profile summary --katex "D:\path\to\katex"
```

## 可选

| 项 | 用途 | 说明 |
|---|---|---|
| `pdftotext` | 手动抽查 PDF 文本；不是工具包依赖，也不供 `toc.py` 使用 | Git for Windows 自带，或单独安装 Poppler |
| 中文字体 | 宋体、黑体 | 缺少时浏览器回退，版式会变 |
| RDKit | `figures\smiles_to_img.py` 把 SMILES 画成结构式 | `python -m pip install rdkit`；只在生成结构式时需要 |
| Matplotlib | `figures\origin_style.py` 的实验报告 Origin 风格作图 | `python -m pip install matplotlib numpy`；只在画实验报告图时需要 |

## VS Code 预览（可选）

在 VS Code 的 Markdown 预览里把 `<!-- 讲解 -->`／`<!-- /讲解 -->`、`<!-- 练习 -->`／`<!-- /练习 -->` 显示成米黄／浅蓝框，依赖第三方扩展 `nettrash.md-vscode` 1.7.0（显示名 md；许可与来源见 [THIRD-PARTY.md](THIRD-PARTY.md)），不随本仓库分发扩展。

装好扩展后，在工具包目录运行：

```powershell
python vscode_md_patch.py --check
python vscode_md_patch.py --apply
```

`--apply` 是默认动作，`--check` 只检查状态，`--revert` 用备份还原原版。打完补丁或还原后重载 VS Code 窗口生效。扩展升级会覆盖补丁，升级后重跑 `--apply`；旧版补丁重跑 `--apply` 会更新为保持源码行数、修复并排滚动同步的新版。脚本默认找 `~\.vscode\extensions\nettrash.md-vscode-1.7.0`，扩展装在别处用 `--ext-dir <目录>`；原文件备份在 `~\.study-notes-kit\vscode-md-backup\nettrash.md-vscode-1.7.0\`，可用 `--backup-dir` 指定。脚本只支持 1.7.0 原版或已打本补丁的版本，其他版本不匹配时直接报错、不改文件。
