"""核心解析的单元测试：python -m unittest discover tests"""
import contextlib
import io
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import md2pdf  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent


def conv(md, **cfg):
    c = {"blank": False}
    c.update(cfg)
    return md2pdf.convert(md, BASE, c)


class Numbering(unittest.TestCase):
    def test_dot_item(self):
        out = conv("1. 第一条")
        self.assertIn("<span class='n'>1.&nbsp;</span>", out)
        self.assertIn("<span class='tx'>第一条</span>", out)

    def test_dot_requires_space_after_point(self):
        out = conv("1.5 倍")
        self.assertIn("<p>1.5 倍</p>", out)

    def test_old_paren_style_is_plain_text(self):
        out = conv("1) 旧写法")
        self.assertNotIn("numitem", out)

    def test_sub_items(self):
        out = conv("1. 甲\n（1）乙\n① 丙")
        self.assertIn("margin-left:2em", out)
        self.assertIn("margin-left:5em", out)


class Hanging(unittest.TestCase):
    def test_jie_marker_and_following_paragraph(self):
        out = conv("**解**：不对。\n\n原电池中阳极是负极。\n\n#### 下一题")
        self.assertIn("class='numitem jie'", out)
        self.assertIn("<b>解</b>：", out)
        self.assertIn("<p style='margin-left:2em'>原电池中阳极是负极。</p>", out)
        self.assertIn("<h4>下一题</h4>", out)

    def test_lian_answers_split_per_line(self):
        out = conv("练 6：A。\n练 7：B。")
        self.assertEqual(out.count("class='numitem lian'"), 2)
        self.assertIn("<span class='n'>练 7：</span>", out)


class Blocks(unittest.TestCase):
    def test_lesson_block(self):
        out = conv("<!-- 讲解 -->\n说明\n<!-- /讲解 -->")
        self.assertIn("<div class='jj'>", out)
        self.assertIn("</div>", out)

    def test_quiz_block_wraps_in_q(self):
        out = conv("<!-- 练习 -->\n**练 1**\n题面\n<!-- /练习 -->")
        self.assertIn("<div class='q'>", out)

    def test_quiz_separator_resets_answer_indentation(self):
        out = conv("<!-- 练习 -->\n++9.3++\n\n**解**：答案\n\n后续\n\n---\n\n++9.7++\n<!-- /练习 -->")
        self.assertIn("<p style='margin-left:2em'>后续</p>", out)
        self.assertIn("<p><span class=\"bb\">9.7</span></p>", out)

    def test_blocks_isolate_and_restore_indentation(self):
        for opening, closing in (("讲解", "/讲解"), ("练习", "/练习")):
            with self.subTest(block=opening):
                md = (f"1. 正文条目\n\n<!-- {opening} -->\n块内开头\n\n"
                      f"（1）块内条目\n\n块内后续\n<!-- {closing} -->\n\n正文后续")
                out = conv(md)
                self.assertIn("<p>块内开头</p>", out)
                self.assertIn("<p style='margin-left:5em'>块内后续</p>", out)
                self.assertIn("<p style='margin-left:2em'>正文后续</p>", out)

    def test_consecutive_blocks_start_without_indentation(self):
        md = ("<!-- 讲解 -->\n① 讲解条目\n<!-- /讲解 -->\n"
              "<!-- 练习 -->\n练习开头\n\n**解**：答案\n<!-- /练习 -->\n"
              "<!-- 讲解 -->\n讲解开头\n<!-- /讲解 -->\n正文")
        out = conv(md)
        for text in ("练习开头", "讲解开头", "正文"):
            self.assertIn(f"<p>{text}</p>", out)

    def test_strip_quick(self):
        md = "正文\n<!-- 讲解 -->\n讲解\n<!-- /讲解 -->\n<!-- 练习 -->\n题\n<!-- /练习 -->\n尾"
        self.assertEqual(md2pdf.strip_blocks(md, True).strip(), "正文\n尾")

    def test_starred_section_dropped_and_quick_renumbered(self):
        md = ("## 第 1 章 甲\n### 一、基础*\n基础正文\n\n### 二、核心\n核心正文\n\n"
              "## 第 2 章 乙\n### 一、补充*\n补充正文\n\n### 二、保留\n保留正文\n")
        quick = md2pdf.strip_blocks(md, True)
        self.assertNotIn("基础正文", quick)
        self.assertNotIn("补充正文", quick)
        self.assertIn("### 一、核心", quick)
        self.assertIn("### 一、保留", quick)
        full = md2pdf.strip_blocks(md, False)
        self.assertIn("### 一、基础*", full)
        self.assertIn("### 二、核心", full)
        self.assertIn("### 二、保留", full)

    def test_no_quick_keeps_blocks(self):
        md = "正文\n<!-- 讲解 -->\n讲解\n<!-- /讲解 -->"
        self.assertIn("讲解", md2pdf.strip_blocks(md, False))


class OmitStarred(unittest.TestCase):
    MD = ("# 实验：X\n\n2026 年 12 月 17 日\n\n"
          "## 一、目的*\n\n目的正文\n<!-- include missing.md -->\n\n"
          "## 二、原理*\n\n### 一、子项\n子项正文\n\n"
          "## 七、实验数据处理\n\n保留正文\n\n### 一、说明\n说明正文\n\n"
          "## 八、实验结论\n\n结论\n\n## 九、讨论\n\n讨论\n")

    def test_drops_starred_sections_without_renumbering(self):
        out = md2pdf.omit_starred_sections(self.MD)
        for text in ("# 实验：X", "2026 年 12 月 17 日", "## 七、实验数据处理", "保留正文",
                     "### 一、说明", "说明正文", "## 八、实验结论", "## 九、讨论"):
            self.assertIn(text, out)
        for text in ("## 一、目的", "目的正文", "<!-- include missing.md -->", "## 二、原理", "子项正文"):
            self.assertNotIn(text, out)

    def test_keeps_everything_when_no_starred_sections(self):
        md = "# 实验\n\n## 七、实验数据处理\n正文\n"
        self.assertEqual(md2pdf.omit_starred_sections(md), md)

    def test_star_marker_is_not_rendered_in_heading(self):
        md = "# 实验：X\n\n## 一、实验项目风险评估*\n\n### 一、子项*\n正文\n\n## 七、实验数据处理\n\n保留正文\n"
        out = conv(md, strip_star=True)
        for text in ("一、实验项目风险评估", "一、子项"):
            self.assertIn(text, out)
        self.assertNotIn("风险评估*", out)
        self.assertNotIn("子项*", out)
        filtered = md2pdf.omit_starred_sections(md)
        self.assertNotIn("实验项目风险评估", filtered)
        self.assertNotIn("子项", filtered)
        self.assertIn("七、实验数据处理", filtered)

    def test_summary_keeps_star_marker_by_default(self):
        out = conv("### 一、基础*\n正文\n")
        self.assertIn("一、基础*", out)


class Blank(unittest.TestCase):
    MD = "1. 题面\n<!-- 空 2 -->"

    def test_blank_on(self):
        out = conv(self.MD, blank=True)
        self.assertIn("class='nobr'", out)
        self.assertIn("class='space2'", out)

    def test_blank_end_drops_rule(self):
        out = conv("1. 题\n<!-- 空 3 end -->", blank=True)
        self.assertIn("class='space3 end'", out)

    def test_blank_off_drops_marker(self):
        out = conv(self.MD, blank=False)
        self.assertNotIn("space", out)
        self.assertNotIn("空", out)

    def test_blank_before_any_element(self):
        out = conv("<!-- 空 2 -->\n正文", blank=True)
        self.assertIn("class='space2'", out)
        self.assertIn("正文", out)


class Inline(unittest.TestCase):
    def test_bold_and_marks(self):
        out = conv("**粗** ==红== ++蓝++ `码`")
        self.assertIn("<b>粗</b>", out)
        self.assertIn("class=\"rr\"", out)
        self.assertIn("class=\"bb\"", out)
        self.assertIn("<code>码</code>", out)

    def test_math_is_left_as_placeholder(self):
        md, items = md2pdf.pull_math("式 $a^2$ 与 $$b$$\n")
        self.assertEqual(len(items), 2)
        self.assertFalse(items[0]["display"])
        self.assertTrue(items[1]["display"])
        self.assertTrue(items[0]["tex"].startswith(r"\displaystyle "))
        self.assertEqual(items[1]["tex"], "b")
        self.assertIn("@@M0@@", md)

    def test_explicit_inline_style_is_kept(self):
        _, items = md2pdf.pull_math(r"$\textstyle \frac{a}{b}$ 与 $\frac{a}{b}$")
        self.assertEqual(items[0]["tex"], r"\textstyle \frac{a}{b}")
        self.assertEqual(items[1]["tex"], r"\displaystyle \frac{a}{b}")

    def test_warns_for_multiple_inline_fractions(self):
        md = r"$\alpha=\frac{t'_{R2}}{t'_{R1}}=\frac{3.05}{2.65}=1.15$"
        self.assertEqual(md2pdf.inline_fraction_warnings(md), [(1, r"\alpha=\frac{t'_{R2}}{t'_{R1}}=\frac{3.05}{2.65}=1.15")])

    def test_ignores_display_code_and_single_fraction(self):
        md = """```latex
$\\frac{a}{b}=\\frac{c}{d}$
```
$$\\frac{a}{b}=\\frac{c}{d}$$
$L/t_\\mathrm{M}$
$\\frac{a}{b}$
"""
        self.assertEqual(md2pdf.inline_fraction_warnings(md), [])

    def test_warning_reports_included_source_line(self):
        with tempfile.TemporaryDirectory() as directory:
            base = pathlib.Path(directory)
            source = base / "main.md"
            included = base / "part.md"
            source.write_text("<!-- include part.md -->\n", encoding="utf-8")
            included.write_text("\n$\\frac{a}{b}=\\frac{c}{d}$\n", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stderr(output):
                md2pdf.warn_inline_fractions(source.read_text(encoding="utf-8"), source, base)
            self.assertIn(f"{included.resolve()}:2:", output.getvalue())


class Toc(unittest.TestCase):
    def test_topic_is_chapter(self):
        self.assertTrue(md2pdf.is_chapter("专题 凝胶化理论"))
        self.assertIn("class='chap'", conv("## 专题 凝胶化理论\n\n正文"))

    def test_rows(self):
        out = md2pdf.render_toc([["标题", "页"], ["---", "---"],
                                 ["**第 1 章 甲**", "1"], ["　一、乙", "2"]])
        self.assertIn("class='row chap'", out)
        self.assertIn("class='row sub'", out)
        self.assertIn("第 1 章 甲", out)


if __name__ == "__main__":
    unittest.main()
