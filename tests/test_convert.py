"""核心解析的单元测试：python -m unittest discover tests"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import md2pdf  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent


def conv(md, **cfg):
    c = {"numbered": "dot", "blank": False}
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

    def test_paren_item_renders_as_dot(self):
        out = conv("1) 第一条", numbered="paren")
        self.assertIn("<span class='n'>1.&nbsp;</span>", out)
        self.assertIn("<span class='tx'>第一条</span>", out)

    def test_paren_style_leaves_dot_line_alone(self):
        out = conv("1. 不是条目", numbered="paren")
        self.assertNotIn("numitem", out)

    def test_sub_items(self):
        out = conv("1. 甲\n（1）乙\n① 丙")
        self.assertIn("margin-left:2em", out)
        self.assertIn("margin-left:5em", out)


class Blocks(unittest.TestCase):
    def test_lesson_block(self):
        out = conv("<!-- 讲解 -->\n说明\n<!-- /讲解 -->")
        self.assertIn("<div class='jj'>", out)
        self.assertIn("</div>", out)

    def test_quiz_block_wraps_in_q(self):
        out = conv("<!-- 练习 -->\n**练 1**\n题面\n<!-- /练习 -->")
        self.assertIn("<div class='q'>", out)

    def test_strip_quick(self):
        md = "正文\n<!-- 讲解 -->\n讲解\n<!-- /讲解 -->\n<!-- 练习 -->\n题\n<!-- /练习 -->\n尾"
        self.assertEqual(md2pdf.strip_blocks(md, True, True).strip(), "正文\n尾")

    def test_strip_only_quiz(self):
        md = "正文\n<!-- 讲解 -->\n讲解\n<!-- /讲解 -->\n<!-- 练习 -->\n题\n<!-- /练习 -->"
        out = md2pdf.strip_blocks(md, False, True)
        self.assertIn("讲解", out)
        self.assertNotIn("题", out)


class Blank(unittest.TestCase):
    MD = "1. 题面\n<!-- 空 2 -->"

    def test_blank_on(self):
        out = conv(self.MD, numbered="paren", blank=True)
        self.assertIn("class='nobr'", out)
        self.assertIn("class='space2'", out)

    def test_blank_end_drops_rule(self):
        out = conv("1. 题\n<!-- 空 3 end -->", numbered="paren", blank=True)
        self.assertIn("class='space3 end'", out)

    def test_blank_off_drops_marker(self):
        out = conv(self.MD, numbered="paren", blank=False)
        self.assertNotIn("space", out)
        self.assertNotIn("空", out)

    def test_blank_before_any_element(self):
        out = conv("<!-- 空 2 -->\n正文", numbered="paren", blank=True)
        self.assertIn("class='space2'", out)
        self.assertIn("正文", out)


class Marks(unittest.TestCase):
    def test_quiz_prefix_configurable(self):
        out = conv("**例 1**\n题面", marks={"quiz": "**例 "})
        self.assertIn("<div class='q'>", out)

    def test_quiz_prefix_empty_disables(self):
        out = conv("**练 1**\n题面", marks={"quiz": ""})
        self.assertNotIn("<div class='q'>", out)

    def test_card_trigger_configurable(self):
        out = conv("### 考点\n\n| a | b |\n|---|---|\n| 1 | 2 |", marks={"card": "考点"})
        self.assertIn("class='cardA'", out)

    def test_card_trigger_empty_disables(self):
        out = conv("### 本章考点卡\n\n| a | b |\n|---|---|\n| 1 | 2 |", marks={"card": ""})
        self.assertNotIn("cardA", out)

    def test_chapter_pattern_can_be_emptied(self):
        out = conv("## 第 1 章 甲", marks={"chapter": ""})
        self.assertNotIn("class='chap'", out)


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
        self.assertTrue(items[0]["display"] is False)
        self.assertTrue(items[1]["display"] is True)
        self.assertIn("@@M0@@", md)


class Toc(unittest.TestCase):
    def test_rows(self):
        out = md2pdf.render_toc([["标题", "页"], ["---", "---"],
                                 ["**第 1 章 甲**", "1"], ["　一、乙", "2"]])
        self.assertIn("class='row chap'", out)
        self.assertIn("class='row sub'", out)
        self.assertIn("第 1 章 甲", out)


if __name__ == "__main__":
    unittest.main()
