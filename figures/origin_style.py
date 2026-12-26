#!/usr/bin/env python3
"""Origin 风格的实验报告 Matplotlib 样式。

只设置公共样式，不含任何实验数据。项目作图脚本先调用 ``apply_style()``，
建好画布后调用 ``style_axes(ax)``，保存时调用 ``savefig(fig, path)``。

字体回退顺序为 Times New Roman → STIXGeneral → SimSun：西文与数字走
Times New Roman，中文走 SimSun。坐标轴标签与图例建议用纯文本 + Unicode
数学斜体/上下标（如 ``浓度 𝑐 / (mmol·L⁻¹)``、``电导率 𝜅 / (mS·cm⁻¹)``），
不要把中文和 ``$...$`` 混写；纯数学注释仍可用 mathtext。
"""

from __future__ import annotations

from pathlib import Path


FONT_FAMILY = ["Times New Roman", "STIXGeneral", "SimSun"]
AXIS_LINEWIDTH = 1.25

STYLE = {
    "font.family": FONT_FAMILY,
    "mathtext.fontset": "stix",
    "font.size": 13,
    "axes.labelsize": 15,
    "xtick.labelsize": 13,
    "ytick.labelsize": 13,
    "axes.linewidth": AXIS_LINEWIDTH,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "xtick.major.size": 5.5,
    "ytick.major.size": 5.5,
    "xtick.minor.size": 2.8,
    "ytick.minor.size": 2.8,
    "xtick.major.width": 1.1,
    "ytick.major.width": 1.1,
    "xtick.minor.width": 0.9,
    "ytick.minor.width": 0.9,
    "axes.grid": False,
    "legend.fontsize": 11.5,
    "legend.frameon": True,
    "legend.fancybox": False,
    "legend.edgecolor": "black",
    "legend.framealpha": 1.0,
    "savefig.dpi": 300,
    "savefig.facecolor": "white",
}


def apply_style():
    """把 Origin 风格写入当前 Matplotlib 全局 rcParams。"""
    import matplotlib

    matplotlib.rcParams.update(STYLE)


def style_axes(ax):
    """给单个坐标轴补上统一的边框线宽；其余样式由 apply_style() 提供。"""
    for spine in ax.spines.values():
        spine.set_linewidth(AXIS_LINEWIDTH)


def new_figure(figsize=(8.2, 5.4), **kwargs):
    """按默认样式新建一个 (fig, ax)，大小可在调用处改。"""
    apply_style()
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=figsize, **kwargs)
    style_axes(ax)
    return fig, ax


def savefig(fig, path, dpi=300):
    """按白底、去白边保存 PNG；目标父目录不存在时自动创建。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")

