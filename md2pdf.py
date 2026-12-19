"""study-notes-kit：Markdown 总结 → PDF 的公共核心。

用法:
    python md2pdf.py <in.md> <out.pdf> --profile summary [--quick]
    python md2pdf.py <in.md> <out.pdf> --profile labreport --from-section "七、实验数据处理"

版式与开关在 profiles/<name>.toml 里，样式表是同目录的 css 文件：

    name       显示名
    css        相对 profiles/ 的样式表
    blank      答题留白 <!-- 空 1/2/3 -->，加 end 去掉虚线

所有版式默认支持 mhchem 化学式 $\\ce{…}$ 与等号条件宏 \\eq{…}。

一级条目固定认 `1. `（点后空格）。

开关:
    --quick          讲解块、练习块、星标节一起去掉（速查版）
    --from-section TXT  只保留文首到第一个 ## 之前的内容 + 匹配的 ## 起至文末
    --katex DIR      覆盖 KaTeX 目录
    --edge EXE       覆盖 Edge 路径
"""
import argparse
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
RENDER_JS = HERE / "katex" / "render.js"
PROFILE_DIR = HERE / "profiles"

EDGE_CANDIDATES = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)

# 一级条目：`1. `（点后空格）；正文行终止与条目用同一模式
NUM_RE = r"^(\d+)\.\s+(.*)$"
NUM_CONT = r"\d+\.\s"


def load_profile(name):
    try:
        import tomllib
    except ImportError:
        sys.exit("需要 Python 3.11+（tomllib）")
    path = PROFILE_DIR / f"{name}.toml"
    if not path.exists():
        names = sorted(p.stem for p in PROFILE_DIR.glob("*.toml"))
        sys.exit(f"没有版式 {name}，可选：{', '.join(names) or '（profiles/ 为空）'}")
    cfg = tomllib.loads(path.read_text(encoding="utf-8"))
    style = cfg.get("css")
    if not style:
        sys.exit(f"{path.name} 缺少 css 字段")
    css_path = PROFILE_DIR / style
    if not css_path.exists():
        sys.exit(f"版式样式表不存在：{css_path}")
    cfg["_css_path"] = css_path
    cfg["_dir"] = path.parent
    return cfg


def resolve_dir(value, env, default):
    """命令行 > 环境变量 > 默认值。"""
    for c in (value, os.environ.get(env), default):
        if c:
            return pathlib.Path(c).expanduser()
    return None


def find_edge(value):
    for c in (value, os.environ.get("EDGE"), *EDGE_CANDIDATES):
        if c and pathlib.Path(c).exists():
            return str(c)
    sys.exit("找不到 Edge：用 --edge 指定 msedge.exe 的路径")


def inline(s):
    s = html.escape(s)
    s = s.replace("\\*", "*")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"==(.+?)==", r'<span class="rr">\1</span>', s)
    s = re.sub(r"\+\+(.+?)\+\+", r'<span class="bb">\1</span>', s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"（(p\d+[–\-~、p\d]*)）", r'<span class="pg">（\1）</span>', s)
    s = re.sub(r"p\d+(?:[–\-]\d+)?", lambda m: f"<span class='nowrap'>{m.group(0)}</span>", s)
    return s


def render_toc(rows):
    body, grp = [], []
    for r in rows:
        if len(r) < 2:
            continue
        t, p = r[0], r[1]
        if not t or t == "标题" or set(t) <= set("-: "):
            continue
        cls = "sub"
        t = t.strip()
        if t.startswith("**") and t.endswith("**"):
            t = t[2:-2]
            cls = "chap"
        if cls == "chap":
            if grp:
                body.append("<div class='grp'>" + "".join(grp) + "</div>")
            grp = []
        grp.append(
            f"<div class='row {cls}'><span class='t'>{inline(t)}</span>"
            f"<span class='dots'></span><span class='pn'>{inline(p)}</span></div>")
    if grp:
        body.append("<div class='grp'>" + "".join(grp) + "</div>")
    return "<div class='toc'><div class='toch'>目录</div>" + "".join(body) + "</div>"


def is_chapter(text):
    return bool(re.match(r"^(第\s*\d+\s*章|专题)", text.strip()))


def convert(md, base, cfg):
    num_re, num_cont = NUM_RE, NUM_CONT
    para_stop = re.compile(r"(#|\||- |> |---|<!|" + num_cont + r"|（\d+）|[①-⑳]|\*\*解\*\*：|练 \d+：)")
    blank = cfg.get("blank", False)

    out, lines, i = [], md.split("\n"), 0
    sub = 0
    block_sub = []
    inq = False
    qb = False
    jjs = False
    jjo = False
    last_text = ""

    def ensureq():
        nonlocal qb
        if inq and not qb:
            out.append("<div class='q'>"); qb = True

    def closeq():
        nonlocal qb
        if qb:
            out.append("</div>"); qb = False
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1; continue
        m = re.match(r"<!-- include (.+?) -->", l.strip())
        if m:
            f = (base / m.group(1)).resolve()
            if f.exists():
                lines[i:i + 1] = f.read_text(encoding="utf-8").split("\n")
                continue
            i += 1; continue
        if blank:
            m = re.match(r"<!-- 空 ([123])( end)? -->", l.strip())
            if m:
                cls = "space" + ("" if m.group(1) == "1" else m.group(1)) + (" end" if m.group(2) else "")
                if out:
                    out[-1] = f"<div class='nobr'>{out[-1]}<div class='{cls}'></div></div>"
                else:
                    out.append(f"<div class='{cls}'></div>")
                i += 1; continue
        if l.strip() == "<!-- break -->":
            out.append("<div style='page-break-before:always'></div>"); i += 1; continue
        if l.strip() == "<!-- TOC -->":
            rows = []; i += 1
            while i < len(lines) and lines[i].strip() != "<!-- /TOC -->":
                if lines[i].startswith("|"):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            i += 1
            out.append(render_toc(rows)); continue
        if l.strip() == "<!-- 讲解 -->":
            closeq()
            block_sub.append(sub)
            out.append("<div class='jj'>"); jjs = True; jjo = True; sub = 0; i += 1; continue
        if l.strip() == "<!-- 练习 -->":
            closeq(); block_sub.append(sub); inq = True; sub = 0; i += 1; continue
        if l.strip() == "<!-- /练习 -->":
            closeq(); inq = False; sub = block_sub.pop() if block_sub else 0; i += 1; continue
        if l.strip() == "<!-- /讲解 -->":
            closeq()
            if jjo:
                out.append("</div>"); jjo = False
            jjs = False; sub = block_sub.pop() if block_sub else 0; i += 1; continue
        if l.strip().startswith("<!--") and l.strip().endswith("-->"):
            i += 1; continue
        m = re.match(r"(#{1,4}) (.*)", l)
        if m:
            closeq()
            sub = 0
            n, txt = len(m.group(1)), m.group(2)
            cls = " class='chap'" if n == 2 and is_chapter(txt) else ""
            out.append(f"<h{n}{cls}>{inline(txt)}</h{n}>"); last_text = txt; i += 1; continue
        m = re.match(r"!\[(.*?)\]\((.+?)\)(?:\{(\d+)%\})?\s*$", l.strip())
        if m:
            cap, path, w = m.group(1), m.group(2), m.group(3) or "60"
            p = pathlib.Path(path)
            if not p.is_absolute():
                p = (base / p).resolve()
            out.append(f"<figure style='margin:5px 0;text-align:center'><img src='{p.as_uri()}' style='max-width:{w}%;max-height:7.0cm;vertical-align:middle'>"
                       + (f"<figcaption style='font-size:9.5pt;color:#555'>{inline(cap)}</figcaption>" if cap else "")
                       + "</figure>")
            i += 1; continue
        if l.strip() == "---":
            if inq:
                closeq(); sub = 0; i += 1; continue
            out.append("<hr>"); i += 1; continue
        if l.strip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            h = "<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>"
            for r in rows[2:]:
                h += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
            ensureq()
            style = f" style='margin-left:{sub}em;margin-right:auto'" if sub else ""
            out.append(f"<div{style}>" + h + "</table></div>"); continue
        if l.strip().startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(lines[i].strip()[2:]); i += 1
            ensureq()
            style = f" style='margin-left:{sub}em'" if sub else ""
            if sub and items and all(x.startswith("**") for x in items):
                for x in items:
                    out.append(f"<div class='mark'{style}>{inline(x)}</div>")
            else:
                out.append(f"<ul{style}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            continue
        m = re.match(num_re, l)
        if m:
            ensureq()
            out.append(f"<div class='numitem' style='margin-left:1em'><span class='n'>{m.group(1)}.&nbsp;</span><span class='tx'>{inline(m.group(2))}</span></div>")
            sub = 2; i += 1; continue
        # 「解：」：标记悬挂，折行与其后各段对齐到冒号后，直到下一个标题
        m = re.match(r"^\*\*解\*\*：\s*(.*)$", l)
        if m:
            ensureq()
            buf = [inline(m.group(1))] if m.group(1) else []
            i += 1
            while i < len(lines) and lines[i].strip() and not para_stop.match(lines[i].strip()):
                buf.append(inline(lines[i].strip())); i += 1
            out.append(f"<div class='numitem jie'><span class='n'><b>解</b>：</span><span class='tx'>{'<br>'.join(buf)}</span></div>")
            sub = 2; continue
        # 答案「练 N：」：标记悬挂，折行对齐到冒号后
        m = re.match(r"^(练 \d+：)\s*(.*)$", l)
        if m:
            ensureq()
            out.append(f"<div class='numitem lian'><span class='n'>{m.group(1)}</span><span class='tx'>{inline(m.group(2))}</span></div>")
            i += 1; continue
        m = re.match(r"^(（\d+）)\s*(.*)$", l)
        if m:
            ensureq()
            out.append(f"<div class='numitem' style='margin-left:2em'><span class='n'>{m.group(1)}&nbsp;</span><span class='tx'>{inline(m.group(2))}</span></div>")
            sub = 5; i += 1; continue
        m = re.match(r"^([①-⑳])\s*(.*)$", l)
        if m:
            ensureq()
            out.append(f"<div class='numitem' style='margin-left:5em'><span class='n'>{m.group(1)}&nbsp;</span><span class='tx'>{inline(m.group(2))}</span></div>")
            sub = 6; i += 1; continue
        if l.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(inline(lines[i][2:])); i += 1
            ensureq()
            out.append("<blockquote>" + "<br>".join(buf) + "</blockquote>"); continue
        ensureq()
        style = f" style='margin-left:{sub}em'" if sub else ""
        buf = []
        while i < len(lines) and lines[i].strip() and not para_stop.match(lines[i].strip()):
            buf.append(inline(lines[i].strip())); i += 1
        if not buf:
            # 行本身被 para_stop 拦住（如注释与正文粘在同一行）时按普通段落吃掉，避免 i 不前进
            buf.append(inline(l.strip())); i += 1
        out.append(f"<p{style}>" + "<br>".join(buf) + "</p>")
        last_text = buf[-1] if buf else last_text
    return "\n".join(out)


MATH_RE = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.S)
INLINE_CODE_RE = re.compile(r"`+.*?`+", re.S)
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


def inline_fraction_warnings(md):
    """列出同一行内公式中含多个堆叠分式的行号。"""
    warnings = []
    fence_char = None
    fence_length = 0

    for line_number, line in enumerate(md.splitlines(), start=1):
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)
            if fence_char is None:
                fence_char, fence_length = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_length:
                fence_char, fence_length = None, 0
            continue
        if fence_char is not None or line.startswith(("    ", "\t")):
            continue

        text = INLINE_CODE_RE.sub("", line)
        for match in MATH_RE.finditer(text):
            if match.group(1) is not None:
                continue
            tex = match.group(2)
            if len(re.findall(r"\\frac\b", tex)) > 1:
                warnings.append((line_number, tex.strip()))

    return warnings


def warn_inline_fractions(md, source, base=None, quick=False):
    sources = [(source, md)]
    include_re = re.compile(r"^<!-- include (.+?) -->\s*$", re.M)
    search_base = base or source.parent
    seen = set()

    while sources:
        current_source, current_md = sources.pop()
        key = current_source.resolve()
        if key in seen:
            continue
        seen.add(key)
        current_md = strip_blocks(current_md, quick)

        for line_number, _ in inline_fraction_warnings(current_md):
            print(
                f"INLINE FRACTION WARNING: {current_source}:{line_number}: "
                "multiple stacked fractions in one inline formula may make the line tall; "
                "consider display math",
                file=sys.stderr,
            )

        for match in include_re.finditer(current_md):
            for parent in (current_source.parent, search_base, search_base.parent,
                           search_base.parent.parent):
                included = (parent / match.group(1)).resolve()
                if included.exists():
                    sources.append((included, included.read_text(encoding="utf-8")))
                    break


def pull_math(md):
    items = []

    def rep(m):
        disp = m.group(1) is not None
        tex = (m.group(1) if disp else m.group(2)).strip()
        if not disp and not re.search(r"\\(?:display|text|script|scriptscript)style\b", tex):
            tex = r"\displaystyle " + tex
        items.append({"tex": tex, "display": disp})
        return f"@@M{len(items)-1}@@"
    return MATH_RE.sub(rep, md), items


def render_math(items, katex_dir):
    if not items:
        return []
    cmd = ["node", str(RENDER_JS)]
    r = subprocess.run(cmd, input=json.dumps(items), capture_output=True,
                       text=True, encoding="utf-8", cwd=str(katex_dir), check=True)
    return json.loads(r.stdout)


_CN_DIGITS = "零一二三四五六七八九"


def cn_number(n):
    if n < 10:
        return _CN_DIGITS[n]
    if n < 20:
        return "十" + (_CN_DIGITS[n % 10] if n % 10 else "")
    if n < 100:
        return _CN_DIGITS[n // 10] + "十" + (_CN_DIGITS[n % 10] if n % 10 else "")
    return str(n)


def _drop_starred_sections(md):
    out, skipping = [], False
    for line in md.split("\n"):
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            skipping = m.group(2).rstrip().endswith("*")
        if not skipping:
            out.append(line)
    return "\n".join(out)


def _renumber_sections(md):
    out, count = [], 0
    for line in md.split("\n"):
        m = re.match(r"^(##|###) (.*)$", line)
        if m:
            if m.group(1) == "##":
                count = 0
            else:
                mm = re.match(r"^[一二三四五六七八九十]+、(.*)$", m.group(2))
                if mm:
                    count += 1
                    line = f"### {cn_number(count)}、{mm.group(1)}"
        out.append(line)
    return "\n".join(out)


def strip_blocks(md, quick):
    if quick:
        md = re.sub(r"^<!-- 讲解 -->[ \t]*\n.*?^<!-- /讲解 -->[ \t]*\n?", "", md, flags=re.M | re.S)
        md = re.sub(r"^<!-- 练习 -->[ \t]*\n.*?^<!-- /练习 -->[ \t]*\n?", "", md, flags=re.M | re.S)
        md = _drop_starred_sections(md)
    return _renumber_sections(md)


def keep_from_section(md, heading):
    """保留文首标题/日期到第一个 ## 之前的内容，再从匹配的 ## 起到文末。"""
    target = heading.strip()
    if target.startswith("## "):
        target = target[3:].strip()
    lines = md.split("\n")
    heads = []
    for i, line in enumerate(lines):
        m = re.match(r"^##\s+(.*)$", line)
        if m:
            heads.append((i, m.group(1).strip()))
    if not heads:
        raise ValueError(f"找不到二级标题「{target}」：文件里没有 ## 标题")
    first = heads[0][0]
    for i, text in heads:
        if text == target:
            return "\n".join(lines[:first] + lines[i:])
    available = "、".join(text for _, text in heads)
    raise ValueError(f"找不到二级标题「{target}」；现有二级标题：{available}")


def expand_includes(md, base):
    def _include(m):
        for b in (base, base.parent, base.parent.parent):
            f = (b / m.group(1)).resolve()
            if f.exists():
                return f.read_text(encoding="utf-8")
        return ""
    return re.sub(r"^<!-- include (.+?) -->\s*$", _include, md, flags=re.M)


def build_html(body, katex_dir, css, script=""):
    katex_css = katex_dir / "node_modules/katex/dist/katex.min.css"
    js = f"<script>{script}</script>" if script else ""
    return (f"<!doctype html><html><head><meta charset='utf-8'>"
            f"<link rel='stylesheet' href='{katex_css.as_uri()}'><style>{css}</style></head>"
            f"<body>{body}{js}</body></html>")


def print_pdf(edge, html_path, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.unlink(missing_ok=True)
    prof = pathlib.Path(tempfile.mkdtemp(prefix="edge-pdf-"))
    # Edge headless 对含空格/中文的用户目录不写文件，静默返回 0；换短 ASCII 目录
    prof_arg = f"{os.environ.get('SystemDrive', 'C:')}/edgeprof-{os.getpid()}"
    try:
        subprocess.run([edge, "--headless=old", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={prof_arg}",
                        f"--print-to-pdf={dst.as_posix()}", html_path.resolve().as_uri()], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
        shutil.rmtree(prof_arg, ignore_errors=True)
    # Edge 先返回 0 再落盘
    for _ in range(120):
        if dst.exists() and dst.stat().st_size > 0:
            break
        time.sleep(0.5)
    if not dst.exists():
        sys.exit(f"Edge 没有写出 PDF：{dst}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Markdown 总结 → PDF")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--profile", required=True, help="profiles/ 下的版式名")
    ap.add_argument("--quick", action="store_true", help="讲解块、练习块、星标节一起去掉（速查版）")
    ap.add_argument("--from-section", metavar="TXT",
                    help="只保留第一个 ## 之前的内容，再从文本等于 TXT 的 ## 到文末（如 七、实验数据处理）")
    ap.add_argument("--katex", help="KaTeX 目录（含 node_modules/katex）")
    ap.add_argument("--edge", help="msedge.exe 路径")
    a = ap.parse_args(argv)

    cfg = load_profile(a.profile)
    katex_dir = resolve_dir(a.katex, "KATEX", HERE / "katex").resolve()
    if not (katex_dir / "node_modules/katex").exists():
        sys.exit(f"KaTeX 没装：{katex_dir} 下没有 node_modules/katex。"
                 f"在该目录跑一次 npm i katex，或用 --katex 指向已装好的目录（见 setup.md）")
    edge = find_edge(a.edge)

    src, dst = pathlib.Path(a.src), pathlib.Path(a.dst)
    base = src.resolve().parent
    md = src.read_text(encoding="utf-8")
    if a.from_section:
        try:
            md = keep_from_section(md, a.from_section)
        except ValueError as exc:
            sys.exit(f"{src}: {exc}")
    warn_inline_fractions(md, src, base, a.quick)
    md = expand_includes(md, base)
    md = strip_blocks(md, a.quick)
    md, items = pull_math(md)
    rendered = render_math(items, katex_dir)
    body = convert(md, base, cfg)
    body = re.sub(r"<p>@@M(\d+)@@</p>", lambda m: f"<div class='disp'>{rendered[int(m.group(1))]}</div>", body)
    body = re.sub(r"@@M(\d+)@@", lambda m: rendered[int(m.group(1))], body)
    for i, it in enumerate(items):
        if "公式错误" in rendered[i]:
            print("MATH ERROR:", it["tex"], file=sys.stderr)

    css = cfg["_css_path"].read_text(encoding="utf-8")
    base_css = HERE / "css" / "base.css"
    if base_css.exists():
        css = base_css.read_text(encoding="utf-8") + "\n" + css
    script = ""
    if cfg.get("fit_tables", False):
        script = (HERE / "js" / "fit_tables.js").read_text(encoding="utf-8")
    doc = build_html(body, katex_dir, css, script)

    html_path = pathlib.Path(tempfile.gettempdir()) / "pdfrender" / (
        hashlib.md5(str(src.resolve()).encode()).hexdigest()[:12] + "-kit.html")
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(doc, encoding="utf-8")

    print_pdf(edge, html_path, dst)
    print(dst, dst.stat().st_size)


if __name__ == "__main__":
    main()
