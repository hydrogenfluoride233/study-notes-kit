# 第三方内容与致谢 · Third-Party Content & Credits

本仓库的代码与文档由作者编写，但其中引用了第三方内容。下面逐项写明来源与许可。这些内容不受本仓库 [LICENSE](LICENSE) 与 [LICENSE-code](LICENSE-code) 覆盖，版权归各自权利人。

## KaTeX

| 项目 | 内容 |
|---|---|
| 用途 | 公式排版，`md2pdf.py` 调用 `katex/render.js` 渲染 `$…$` 与 `$$…$$` |
| 许可 | MIT，<https://katex.org/> |
| 是否入库 | 否。`katex/node_modules` 由使用者按 `setup.md` 自行 `npm install`，只把 `render.js` 与 `package.json` 放在库里 |

## 样例里的课件插图

`样例-色谱第14章.md` 引用了四张图（`辅助文档/色谱/ch14-p10-排阻.png`、`ch14-p18-色谱峰.png`、`ch14-p23-保留值.png`、`ch14-p26-皂膜流量计.png`），`样例-电化学第11章.md` 引用了三张图（`辅助文档/电化学/ch11-p09-分解电压.png`、`ch11-p11-析出电位.png`、`ch11-p16-扩散层.png`），都截自吉林大学化学学院仪器分析课程的教学课件。

| 项目 | 内容 |
|---|---|
| 版权 | 归任课教师 |
| 是否入库 | 否。两份样例只保留文字，图不在本仓库，直接复制样例会缺图 |
| 使用 | 只是学习范围内的引用，本仓库不因此取得任何授权 |

## nettrash.md-vscode

| 项目 | 内容 |
|---|---|
| 用途 | VS Code 的 Markdown 预览扩展；`vscode_md_patch.py` 给它补上讲解／练习色块显示 |
| 版本 / 扩展 ID | 1.7.0 / `nettrash.md-vscode`（显示名 md） |
| 来源 | <https://github.com/nettrash/md.vscode> |
| 许可 | MIT，版权归 nettrash；上游发行包自带许可文件 |
| 是否入库 | 否。使用者自行安装扩展；本仓库只放自己的补丁脚本，不包含上游代码或扩展文件 |

## 遗漏与联系

本清单按作者记录整理，可能有遗漏。如果你是本仓库中某个图表、译名或代码的权利人而没有被列入，或者希望以别的方式处理你的作品，请在仓库 Issue 里说明，会补充署名，或按你的意愿替换、移除。
