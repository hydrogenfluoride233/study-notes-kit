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
