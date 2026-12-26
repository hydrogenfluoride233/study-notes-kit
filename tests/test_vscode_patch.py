"""VS Code Markdown 预览补丁的单元测试：python -m unittest discover tests"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import vscode_md_patch  # noqa: E402


class VscodePatch(unittest.TestCase):
    def test_patch_and_restore_js_and_css(self):
        js = "prefix\n" + vscode_md_patch.ORIGINAL_DG + "\nsuffix\n"
        patched = vscode_md_patch.patch_extension_js(js)
        self.assertIn("dgWrapStart(e)", patched)
        self.assertIn('"# MDJJSTART"', patched)
        self.assertIn('<div class="jj-vscode">', patched)
        self.assertNotIn("code-line", vscode_md_patch.JS_HELPERS)
        self.assertTrue(patched.endswith(vscode_md_patch.JS_HELPERS))
        self.assertEqual(vscode_md_patch.restore_extension_js(patched), js)
        css = "body {}\n"
        patched_css = vscode_md_patch.patch_preview_css(css)
        self.assertIn(".jj-vscode", patched_css)
        self.assertIn(".lx-vscode", patched_css)
        self.assertEqual(vscode_md_patch.restore_preview_css(patched_css), css)

    def test_unknown_content_is_rejected(self):
        with self.assertRaises(vscode_md_patch.PatchError):
            vscode_md_patch.patch_extension_js("function dg(e,t){return 'changed'}")
        with self.assertRaises(vscode_md_patch.PatchError):
            vscode_md_patch.restore_extension_js("prefix")
        with self.assertRaises(vscode_md_patch.PatchError):
            vscode_md_patch.patch_preview_css("body {}\n" + vscode_md_patch.CSS_APPEND)
        with self.assertRaises(vscode_md_patch.PatchError):
            vscode_md_patch.restore_preview_css("body {}\n")

    def test_state_detection(self):
        data = b"x"
        self.assertEqual(vscode_md_patch.file_state(data, vscode_md_patch.sha256_bytes(data), "other"), "original")
        self.assertEqual(vscode_md_patch.file_state(data, "other", vscode_md_patch.sha256_bytes(data)), "patched")
        self.assertEqual(vscode_md_patch.file_state(data, "a", "b"), "unknown")

    def test_old_patch_upgrades_without_losing_restore(self):
        js = "prefix\n" + vscode_md_patch.ORIGINAL_DG + "\nsuffix\n"
        expected = vscode_md_patch.patch_extension_js(js)
        for helpers in (vscode_md_patch.OLD_JS_HELPERS, vscode_md_patch.PREV_JS_HELPERS):
            old_patched = js.replace(vscode_md_patch.ORIGINAL_DG, vscode_md_patch.PATCHED_DG) + helpers
            self.assertEqual(vscode_md_patch.restore_extension_js(old_patched), js)
            upgraded = vscode_md_patch.upgrade_extension_js(old_patched)
            self.assertEqual(upgraded, expected)
            self.assertIn('"# MDJJSTART"', upgraded)
