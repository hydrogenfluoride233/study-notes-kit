"""把 SMILES 画成键线式，输出 SVG（推荐，矢量）或 PNG。

用法:
    python smiles_to_img.py "O=C(O)c1ccc(C(=O)O)cc1" "D:\\.学习资料\\高分子化学\\图\\对苯二甲酸.svg"
    python smiles_to_img.py "O=C1CCCCCN1" "辅助文档/02 逐步聚合/己内酰胺.png" --width 360 --height 260

依赖 RDKit：pip install rdkit
SVG 用 Markdown 图片语法引用：![说明](../辅助文档/<章节>/xxx.svg){60%}
"""
import argparse
import pathlib
import sys

from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D


def main(argv=None):
    ap = argparse.ArgumentParser(description="SMILES → 键线式 SVG/PNG")
    ap.add_argument("smiles")
    ap.add_argument("output")
    ap.add_argument("--width", type=int, default=320)
    ap.add_argument("--height", type=int, default=240)
    a = ap.parse_args(argv)

    mol = Chem.MolFromSmiles(a.smiles)
    if mol is None:
        sys.exit(f"SMILES 解析失败：{a.smiles}")
    rdDepictor.Compute2DCoords(mol)

    out = pathlib.Path(a.output)
    suffix = out.suffix.lower()
    if suffix == ".svg":
        drawer = rdMolDraw2D.MolDraw2DSVG(a.width, a.height)
    elif suffix == ".png":
        drawer = rdMolDraw2D.MolDraw2DCairo(a.width, a.height)
    else:
        sys.exit("输出文件只支持 .svg 或 .png")

    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    out.parent.mkdir(parents=True, exist_ok=True)
    if suffix == ".svg":
        out.write_text(drawer.GetDrawingText(), encoding="utf-8")
    else:
        out.write_bytes(drawer.GetDrawingText())
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
