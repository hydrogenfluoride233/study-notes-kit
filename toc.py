"""给总结 md 生成静态目录页码。

用法:
    python toc.py <in.md> <out.pdf> --profile instr [--quick]

md 里要有标记:
    <!-- TOC -->
    <!-- /TOC -->
两块之间的内容会被替换成「标题 | 页」表，条目取自 `## `、`### ` 标题。

页码先渲染一遍临时副本（同目录，图才解析得到），每个标题后挂一个 ASCII 记号，
渲染完用 pdftotext 读回每个记号落在第几页。
"""
import argparse
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
MD2PDF = HERE / "md2pdf.py"
START, END = "<!-- TOC -->", "<!-- /TOC -->"


def pdf_pages(pdf):
    r = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), "-"],
                       capture_output=True, text=True, encoding="utf-8", check=True)
    return r.stdout.split("\f")


def build(headings, pagemap):
    rows = ["| 标题 | 页 |", "|---|---|"]
    for i, (lvl, text) in enumerate(headings):
        page = pagemap.get(i, "")
        name = ("　" + text) if lvl == "###" else ("**" + text + "**")
        rows.append(f"| {name} | {page} |")
    return "\n".join(rows) + "\n"


def set_toc(md_path, body):
    s = md_path.read_text(encoding="utf-8")
    i, j = s.index(START), s.index(END)
    new = s[:i + len(START)] + "\n\n" + body + "\n" + s[j:]
    md_path.write_text(new, encoding="utf-8", newline="")


def render(md_path, pdf, a, flags):
    cmd = [sys.executable, str(MD2PDF), str(md_path), str(pdf), "--profile", a.profile, *flags]
    for opt in ("katex", "edge"):
        value = getattr(a, opt)
        if value:
            cmd += [f"--{opt}", value]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def main(argv=None):
    ap = argparse.ArgumentParser(description="生成静态目录页码")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--profile", required=True)
    ap.add_argument("--quick", action="store_true", help="讲解块、练习块一起去掉")
    ap.add_argument("--formal", action="store_true", help="只去讲解（旧开关）")
    ap.add_argument("--noquestions", action="store_true", help="只去练习（旧开关）")
    ap.add_argument("--katex", help="KaTeX 目录")
    ap.add_argument("--edge", help="msedge.exe 路径")
    a = ap.parse_args(argv)
    flags = [f for f in ("--quick", "--formal", "--noquestions") if getattr(a, f[2:])]

    md = pathlib.Path(a.src).resolve()
    pdf = pathlib.Path(a.dst)
    src = md.read_text(encoding="utf-8")
    try:
        i = src.index(START)
        j = src.index(END)
    except ValueError:
        sys.exit(f"{md} 里没有完整的目录标记：要同时有 {START} 和 {END}；"
                 f"不想要目录的 md 直接走 md2pdf.py，不用 toc.py")
    outside = src[:i] + src[j:]
    heads = [(m.group(1), m.group(2).strip())
             for m in re.finditer(r"^(##|###) (.+)$", outside, re.M)]

    # 第一遍：临时副本，每个标题后缀一个记号
    tok = [f"ZZH{n:03d}ZZ" for n in range(len(heads))]
    lines, k = [], 0
    for ln in src.split("\n"):
        m = re.match(r"^(##|###) (.+)$", ln)
        if m and k < len(heads):
            ln = f"{m.group(1)} {m.group(2)} {tok[k]}"
            k += 1
        lines.append(ln)
    tmp_md = md.parent / "_toc_pass1.md"
    tmp_pdf = md.parent / "_toc_pass1.pdf"
    tmp_md.write_text("\n".join(lines), encoding="utf-8", newline="")
    flat = []
    try:
        render(tmp_md, tmp_pdf, a, flags)
        flat = ["".join(p.split()) for p in pdf_pages(tmp_pdf)]
        pagemap = {}
        for n, t in enumerate(tok):
            for pid, text in enumerate(flat):
                if t in text:
                    pagemap[n] = str(pid + 1)
                    break
    finally:
        tmp_md.unlink(missing_ok=True)
        tmp_pdf.unlink(missing_ok=True)

    set_toc(md, build(heads, pagemap))
    render(md, pdf, a, flags)
    print(md, len(heads), "headings, pages", len(flat), "missing",
          [i for i in range(len(heads)) if i not in pagemap])


if __name__ == "__main__":
    main()
