#!/usr/bin/env python3
"""给 nettrash.md-vscode 1.7.0 的 Markdown 预览补上讲解/练习色块。

只改扩展目录里的 dist/extension.js 与 media/preview/md-preview.css；
修改前把 1.7.0 原文件备份到扩展目录外。扩展升级后需重新运行。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


EXT_DIR_NAME = "nettrash.md-vscode-1.7.0"
DEFAULT_EXT_DIR = Path.home() / ".vscode" / "extensions" / EXT_DIR_NAME
DEFAULT_BACKUP_DIR = Path.home() / ".study-notes-kit" / "vscode-md-backup" / EXT_DIR_NAME
JS_REL = Path("dist") / "extension.js"
CSS_REL = Path("media") / "preview" / "md-preview.css"
BACKUP_JS = "extension.js.orig"
BACKUP_CSS = "md-preview.css.orig"

ORIGINAL_JS_SHA256 = "dc32e6db206c53049258f9712bb6981c57d913847727f3e57a2cf443d8e80466"
ORIGINAL_CSS_SHA256 = "36477f5440a3b17d835a60953ad233686bf17c253eb255b494f7d506426f898e"
OLD_PATCHED_JS_SHA256S = {
    "c026f680178a0f39b4fb028182415000a3bc2becbdec5226f588bb0f13f04171",
    "6a8eb241efeb335f93ecb21435fe3b2ed39dd93a121e2543f954a3e079a55bdb",
}
PATCHED_JS_SHA256 = "b1f607d09d3887537a76f6d14555b7f7df591272c7889c8e3a25b91e9a223838"
PATCHED_CSS_SHA256 = "099f98d69932830636a605e031e4a59ef026136c593de3012557bf9a56e24ec9"

ORIGINAL_DG = (
    'function dg(e,t){let n=gg(t),r=he(n),i=Bt(),{html:o,needs:s}=Ee(e,'
    '{title:"",dark:i,sourceLines:!0,diagramSources:!0,plot:r.plot,engines:ug(r)}),'
    'a=fg(r,s);return`<div ${Ui(r,i)} ${Sa}="${a}">'
)
PATCHED_DG = (
    'function dg(e,t){let n=gg(t),r=he(n),i=Bt(),{html:o,needs:s}=Ee(dgWrapStart(e),'
    '{title:"",dark:i,sourceLines:!0,diagramSources:!0,plot:r.plot,engines:ug(r)}),'
    'a=fg(r,s);o=dgWrapEnd(o);return`<div ${Ui(r,i)} ${Sa}="${a}">'
)

OLD_JS_HELPERS = r'''function dgWrapStart(e){
  return e
    .replace(/^<!-- 讲解 -->[ \t]*$/gm, "\n\nMDJJSTART\n\n")
    .replace(/^<!-- \/讲解 -->[ \t]*$/gm, "\n\nMDJJEND\n\n")
    .replace(/^<!-- 练习 -->[ \t]*$/gm, "\n\nMDLXSTART\n\n")
    .replace(/^<!-- \/练习 -->[ \t]*$/gm, "\n\nMDLXEND\n\n");
}
function dgWrapEnd(o){
  return o
    .replace(/<p[^>]*>MDJJSTART<\/p>/g, '<div class="jj-vscode">')
    .replace(/<p[^>]*>MDJJEND<\/p>/g, '</div>')
    .replace(/<p[^>]*>MDLXSTART<\/p>/g, '<div class="lx-vscode">')
    .replace(/<p[^>]*>MDLXEND<\/p>/g, '</div>');
}
'''

PREV_JS_HELPERS = r'''function dgWrapStart(e){
  return e
    .replace(/^<!-- 讲解 -->[ \t]*$/gm, "\n\nMDJJSTART\n\n")
    .replace(/^<!-- \/讲解 -->[ \t]*$/gm, "\n\nMDJJEND\n\n")
    .replace(/^<!-- 练习 -->[ \t]*$/gm, "\n\nMDLXSTART\n\n")
    .replace(/^<!-- \/练习 -->[ \t]*$/gm, "\n\nMDLXEND\n\n");
}
function dgWrapEnd(o){
  return o
    .replace(/<p[^>]*data-line="(\d+)"[^>]*>MDJJSTART<\/p>/g, '<div class="jj-vscode code-line" data-line="$1">')
    .replace(/<p[^>]*>MDJJEND<\/p>/g, '</div>')
    .replace(/<p[^>]*data-line="(\d+)"[^>]*>MDLXSTART<\/p>/g, '<div class="lx-vscode code-line" data-line="$1">')
    .replace(/<p[^>]*>MDLXEND<\/p>/g, '</div>');
}
'''

JS_HELPERS = r'''function dgWrapStart(e){
  return e
    .replace(/^<!-- 讲解 -->[ \t]*$/gm, "# MDJJSTART")
    .replace(/^<!-- \/讲解 -->[ \t]*$/gm, "# MDJJEND")
    .replace(/^<!-- 练习 -->[ \t]*$/gm, "# MDLXSTART")
    .replace(/^<!-- \/练习 -->[ \t]*$/gm, "# MDLXEND");
}
function dgWrapEnd(o){
  return o
    .replace(/<h1[^>]*>MDJJSTART<\/h1>/g, '<div class="jj-vscode">')
    .replace(/<h1[^>]*>MDJJEND<\/h1>/g, '</div>')
    .replace(/<h1[^>]*>MDLXSTART<\/h1>/g, '<div class="lx-vscode">')
    .replace(/<h1[^>]*>MDLXEND<\/h1>/g, '</div>');
}
'''

CSS_APPEND = '''
/* DSH: preview styling for 讲解 / 练习 comment-delimited blocks */
.jj-vscode { background: rgba(201, 165, 92, 0.14); border-left: 3px solid #c9a55c; border-radius: 2px; padding: 8px 12px; margin: 10px 0; }
.jj-vscode::before { content: "讲解"; display: block; color: #c9a55c; font-weight: 600; font-size: 0.82em; margin-bottom: 2px; letter-spacing: 0.05em; }
.lx-vscode { background: rgba(108, 155, 210, 0.10); border-left: 3px solid #6c9bd2; border-radius: 2px; padding: 8px 12px; margin: 10px 0; }
.lx-vscode::before { content: "练习"; display: block; color: #6c9bd2; font-weight: 600; font-size: 0.82em; margin-bottom: 2px; letter-spacing: 0.05em; }
'''


class PatchError(RuntimeError):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def patch_extension_js(text: str) -> str:
    if text.count(ORIGINAL_DG) != 1:
        raise PatchError("extension.js 不是 nettrash.md-vscode 1.7.0 的原版（dg 片段不匹配）")
    return text.replace(ORIGINAL_DG, PATCHED_DG) + JS_HELPERS


def restore_extension_js(text: str) -> str:
    for helpers in (JS_HELPERS, PREV_JS_HELPERS, OLD_JS_HELPERS):
        if text.endswith(helpers):
            base = text[: -len(helpers)]
            if base.count(PATCHED_DG) != 1:
                raise PatchError("extension.js 的补丁片段不匹配")
            return base.replace(PATCHED_DG, ORIGINAL_DG)
    raise PatchError("extension.js 末尾没有本工具的补丁片段")


def upgrade_extension_js(text: str) -> str:
    if text.endswith(JS_HELPERS):
        raise PatchError("extension.js 已经是最新补丁")
    for helpers in (PREV_JS_HELPERS, OLD_JS_HELPERS):
        if text.endswith(helpers):
            return text[: -len(helpers)] + JS_HELPERS
    raise PatchError("extension.js 不是本工具的旧版补丁")


def patch_preview_css(text: str) -> str:
    if text.endswith(CSS_APPEND):
        raise PatchError("md-preview.css 已经打过补丁")
    return text + CSS_APPEND


def restore_preview_css(text: str) -> str:
    if not text.endswith(CSS_APPEND):
        raise PatchError("md-preview.css 末尾没有本工具的补丁片段")
    return text[: -len(CSS_APPEND)]


def file_state(data: bytes, original_sha: str, patched_sha: str) -> str:
    digest = sha256_bytes(data)
    if digest == original_sha:
        return "original"
    if digest == patched_sha:
        return "patched"
    return "unknown"


def _js_state(data: bytes) -> str:
    digest = sha256_bytes(data)
    if digest == ORIGINAL_JS_SHA256:
        return "original"
    if digest == PATCHED_JS_SHA256:
        return "patched"
    if digest in OLD_PATCHED_JS_SHA256S:
        return "old_patched"
    return "unknown"


def _check_extension_dir(ext_dir: Path) -> None:
    pkg_path = ext_dir / "package.json"
    if not pkg_path.is_file():
        raise PatchError(f"找不到扩展 package.json：{pkg_path}；请先安装 nettrash.md-vscode 1.7.0")
    try:
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PatchError(f"读不了扩展 package.json：{exc}") from exc
    got = (pkg.get("publisher"), pkg.get("name"), pkg.get("version"))
    if got != ("nettrash", "md-vscode", "1.7.0"):
        raise PatchError(
            f"仅支持 nettrash.md-vscode 1.7.0；找到的是 {got[0]}.{got[1]} {got[2]}（{ext_dir}）"
        )


def _read_files(ext_dir: Path) -> tuple[bytes, bytes]:
    js_path, css_path = ext_dir / JS_REL, ext_dir / CSS_REL
    for p in (js_path, css_path):
        if not p.is_file():
            raise PatchError(f"扩展目录缺少文件：{p}")
    return js_path.read_bytes(), css_path.read_bytes()


def _original_bytes(data: bytes, state: str, kind: str) -> bytes:
    if state == "original":
        return data
    if state not in ("patched", "old_patched"):
        raise PatchError(f"{kind} 与 nettrash.md-vscode 1.7.0 的已知内容不匹配；可能已被更新或改过，未改动文件")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise PatchError(f"{kind} 不是 UTF-8：{exc}") from exc
    if kind == "dist/extension.js":
        return restore_extension_js(text).encode("utf-8")
    return restore_preview_css(text).encode("utf-8")


def _ensure_backup(
    backup_dir: Path,
    js_bytes: bytes,
    css_bytes: bytes,
    js_state: str,
    css_state: str,
) -> tuple[Path, Path]:
    orig_js = _original_bytes(js_bytes, js_state, "dist/extension.js")
    orig_css = _original_bytes(css_bytes, css_state, "media/preview/md-preview.css")
    if sha256_bytes(orig_js) != ORIGINAL_JS_SHA256 or sha256_bytes(orig_css) != ORIGINAL_CSS_SHA256:
        raise PatchError("还原出的原文件哈希不符，拒绝写备份")
    backup_dir.mkdir(parents=True, exist_ok=True)
    js_backup, css_backup = backup_dir / BACKUP_JS, backup_dir / BACKUP_CSS
    for path, data in ((js_backup, orig_js), (css_backup, orig_css)):
        if path.exists() and sha256_bytes(path.read_bytes()) != sha256_bytes(data):
            raise PatchError(f"备份文件已存在且内容不是 1.7.0 原版：{path}")
        if not path.exists():
            path.write_bytes(data)
    return js_backup, css_backup


def _status_text(state: str) -> str:
    return {"original": "未打补丁", "patched": "已打补丁", "old_patched": "旧版补丁（可更新）"}.get(state, "未知")


def _cmd_check(ext_dir: Path, backup_dir: Path) -> int:
    _check_extension_dir(ext_dir)
    js_bytes, css_bytes = _read_files(ext_dir)
    js_state = _js_state(js_bytes)
    css_state = file_state(css_bytes, ORIGINAL_CSS_SHA256, PATCHED_CSS_SHA256)
    print(f"扩展：{ext_dir}")
    print(f"dist/extension.js：{_status_text(js_state)}")
    print(f"media/preview/md-preview.css：{_status_text(css_state)}")
    print(f"备份目录：{backup_dir}")
    if "unknown" in (js_state, css_state):
        print("状态：不认识的扩展内容（仅支持 nettrash.md-vscode 1.7.0 原版或已打补丁版）")
        return 1
    if js_state == css_state == "patched":
        print("状态：已打补丁；重载 VS Code 窗口后生效")
    elif js_state == "old_patched" and css_state == "patched":
        print("状态：旧版补丁；运行 --apply 更新为保持源码行数的新版")
    elif js_state == css_state == "original":
        print("状态：未打补丁；运行 --apply 应用")
    else:
        print("状态：部分打补丁；运行 --apply 补齐")
    return 0


def _cmd_apply(ext_dir: Path, backup_dir: Path) -> int:
    _check_extension_dir(ext_dir)
    js_path, css_path = ext_dir / JS_REL, ext_dir / CSS_REL
    js_bytes, css_bytes = _read_files(ext_dir)
    js_state = _js_state(js_bytes)
    css_state = file_state(css_bytes, ORIGINAL_CSS_SHA256, PATCHED_CSS_SHA256)
    if "unknown" in (js_state, css_state):
        raise PatchError("扩展文件与 nettrash.md-vscode 1.7.0 的已知内容不匹配；可能已被更新或改过，未改动文件")
    # 先把原版备份到扩展外，再写补丁。
    _ensure_backup(backup_dir, js_bytes, css_bytes, js_state, css_state)
    if js_state == css_state == "patched":
        print("补丁已存在，无需重复应用；重载 VS Code 窗口后生效。")
        print(f"备份目录：{backup_dir}")
        return 0
    if js_state == "patched":
        js_out = js_bytes
    elif js_state == "old_patched":
        js_out = upgrade_extension_js(js_bytes.decode("utf-8")).encode("utf-8")
    else:
        js_out = patch_extension_js(js_bytes.decode("utf-8")).encode("utf-8")
    css_out = css_bytes if css_state == "patched" else patch_preview_css(css_bytes.decode("utf-8")).encode("utf-8")
    if sha256_bytes(js_out) != PATCHED_JS_SHA256 or sha256_bytes(css_out) != PATCHED_CSS_SHA256:
        raise PatchError("生成的补丁哈希不符，未写文件")
    js_path.write_bytes(js_out)
    css_path.write_bytes(css_out)
    if js_state == "old_patched":
        print("已更新到新版补丁（保持源码行数、修复并排滚动同步）；重载 VS Code 窗口后生效。")
    else:
        print("已打补丁；重载 VS Code 窗口后生效。")
    print(f"备份目录：{backup_dir}")
    return 0


def _cmd_revert(ext_dir: Path, backup_dir: Path) -> int:
    _check_extension_dir(ext_dir)
    js_path, css_path = ext_dir / JS_REL, ext_dir / CSS_REL
    js_bytes, css_bytes = _read_files(ext_dir)
    js_state = _js_state(js_bytes)
    css_state = file_state(css_bytes, ORIGINAL_CSS_SHA256, PATCHED_CSS_SHA256)
    if js_state == css_state == "original":
        print("当前就是未打补丁的原版，无需还原。")
        return 0
    if "unknown" in (js_state, css_state):
        raise PatchError("扩展文件与已知原版/补丁版都不匹配，未改动文件")
    js_backup, css_backup = _ensure_backup(backup_dir, js_bytes, css_bytes, js_state, css_state)
    orig_js, orig_css = js_backup.read_bytes(), css_backup.read_bytes()
    if sha256_bytes(orig_js) != ORIGINAL_JS_SHA256 or sha256_bytes(orig_css) != ORIGINAL_CSS_SHA256:
        raise PatchError("备份文件哈希不符，未还原")
    js_path.write_bytes(orig_js)
    css_path.write_bytes(orig_css)
    print("已还原成 nettrash.md-vscode 1.7.0 原版；重载 VS Code 窗口后生效。")
    print(f"备份目录：{backup_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="给 nettrash.md-vscode 1.7.0 的 Markdown 预览补上讲解/练习色块")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="只检查状态，不改文件")
    mode.add_argument("--apply", action="store_true", help="打补丁（默认）")
    mode.add_argument("--revert", action="store_true", help="用备份还原原版")
    ap.add_argument("--ext-dir", type=Path, help=f"扩展目录（默认 {DEFAULT_EXT_DIR}）")
    ap.add_argument("--backup-dir", type=Path, help=f"备份目录（默认 {DEFAULT_BACKUP_DIR}）")
    args = ap.parse_args(argv)
    ext_dir = (args.ext_dir or DEFAULT_EXT_DIR).expanduser()
    backup_dir = (args.backup_dir or DEFAULT_BACKUP_DIR).expanduser()
    try:
        if args.check:
            return _cmd_check(ext_dir, backup_dir)
        if args.revert:
            return _cmd_revert(ext_dir, backup_dir)
        return _cmd_apply(ext_dir, backup_dir)
    except PatchError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
