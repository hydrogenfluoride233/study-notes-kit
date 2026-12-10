# 环境

## 必需

| 项 | 用途 | 说明 |
|---|---|---|
| Python 3.11+ | 跑 `md2pdf.py`、`toc.py` | 读版式配置要 `tomllib` |
| Node.js | 调 KaTeX 把公式排成 HTML | 任意较新的 LTS 即可 |
| KaTeX 0.19 | 公式 | 在 `katex\` 下执行一次 `npm i katex`，装进 `katex\node_modules`；不入库。仓库默认用它，装好后命令不带 `--katex` |
| Edge | 无头打印 PDF | Windows 默认装在 `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`，不在默认位置用 `--edge` 指定 |

`katex\render.js` 只要求所给目录下有 `node_modules\katex`。不想在仓库里装，就用 `--katex` 指向已经装好的别处；本机现成的一份在仪器分析那边（含 mhchem）：

```powershell
python md2pdf.py in.md out.pdf --profile instr --katex "D:\.学习资料\仪器分析\tools\katex"
```

## 可选

| 项 | 用途 |
|---|---|
| `pdftotext` | `toc.py` 读回标题落在第几页；Git for Windows 自带，或装 poppler |
| 中文字体 | 宋体、黑体；没有时浏览器回退，版式会变 |
