"""Behavioral tests; generated README fixtures stay in temporary directories."""
import contextlib
import base64
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import parse_qs, urlparse
from unittest.mock import patch
import xml.etree.ElementTree as ET

import readme_structure as rs


def plan(**changes):
    # Synthetic fixture metadata only; these are not test claims about a real repository.
    result = dict(version=2, title="Demo", language="zh", modules=[],
                  documentation=False, contributing=True, license=False, toc="auto",
                  badges=dict(language="python", language_version="3.8.10",
                              language_evidence="Fixture venv: python --version -> Python 3.8.10",
                              build_status="not-tested", build_evidence="Synthetic fixture; no project tests run.", ai="codex"))
    result.update(changes)
    return result


def filled(config):
    def replace(match):
        key = match.group(1)
        if key == "description":
            return "A small tool for processing project data."
        if key in ("install", "usage"):
            return "Run from the repository root:\n\n```sh\npython main.py --help\n```"
        if key == "badges":
            return "\n".join(rs.badge_lines(config))
        if key == "banner":
            return "![Project](assets/banner.png)"
        return "Verified project details and references."
    def fill_block(match):
        key = match.group(1)
        if key == "install":
            prompt = rs.INSTALL_PARTS["dependencies"][2 if config["language"] == "zh" else 3]
            body = match.group(2).replace("<!-- TODO: " + prompt + " -->", "| Python | 3.8.10 | Run the fixture |")
            body = re.sub(r"<!-- TODO: .*? -->", lambda m: "Verified setup details.\n\n```sh\npython --version\n```", body)
        else:
            body = replace(match)
        return "<!-- section:{0}:start -->\n{1}\n<!-- section:{0}:end -->".format(key, body)
    text = re.sub(r"<!-- section:([^:]+):start -->\n(.*?)\n<!-- section:\1:end -->", fill_block, rs.outline(config), flags=re.S)
    text = text.replace("<!-- TODO: " + rs.TEXT[config["language"]]["heading-case"] + " -->", "")
    return text.replace("<!-- review:heading-case:pending -->", rs.heading_review_marker(text))


class StructureTests(unittest.TestCase):
    def test_forbidden_prose_blocks_draft_and_final_but_not_code(self):
        p = plan()
        text = filled(p)
        for sentence in ("为避免版本混淆，请核对版本。", "为了避免误解，这是历史示例。",
                         "示例不代表其他版本的结果。", "此图并不意味着功能可用。",
                         "Check versions to avoid errors.", "This does not imply compatibility."):
            changed = text.replace("<!-- section:contributing:end -->", sentence + "\n<!-- section:contributing:end -->")
            self.assertTrue(any("Forbidden prose" in m for _, m in rs.check_text(changed, p)))
            self.assertTrue(any("Forbidden prose" in m for _, m in rs.check_text(rs.strip_markers(changed), p, final=True)))
        sample = "\n```text\n为避免改动原始日志\n```\n日志字段为 `不代表`。\n<!-- 为避免改动注释 -->\n"
        self.assertEqual([], rs.check_text(text.replace("<!-- section:contributing:end -->", sample + "<!-- section:contributing:end -->"), p))
        direct = text.replace("<!-- section:contributing:end -->", "运行前核对版本。截图展示输入区、汇编高亮和输出区。\n<!-- section:contributing:end -->")
        self.assertEqual([], rs.check_text(direct, p))

    def test_content_scope_recorded_and_confirmation_arguments_required(self):
        for scope in rs.CONTENT_SCOPES:
            p = plan(content_scope=scope)
            self.assertEqual([], rs.check_text(filled(p), p))
        with self.assertRaises(ValueError):
            rs.validate_plan(plan(content_scope="anything"))
        # Historical plans still work; new init calls cannot silently choose a scope/status.
        rs.validate_plan(plan())
        base = ["init", "--title", "Demo", "--project-language", "python", "--language-version", "3.8.10",
                "--language-evidence", "Fixture version output", "--build-evidence", "User confirmed passing", "--ai", "codex"]
        for missing in (["--build-status", "passing"], ["--content-scope", "standard"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                rs.parser().parse_args(base + missing)
            self.assertEqual(2, error.exception.code)
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "draft.md"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(0, rs.main(base + ["--build-status", "passing", "--content-scope", "quickstart", "--output", str(draft)]))
            config = rs.load_plan(rs.default_plan(draft))
            self.assertEqual("quickstart", config["content_scope"])
            self.assertEqual("passing", config["badges"]["build_status"])

    def flow_draft(self, config, image="![Usage guide](assets/usage-flow.svg)"):
        text = filled(config)
        old_review = rs.heading_review_marker(text)
        title = rs.TEXT[config["language"]]["usage-flow"]
        text = text.replace("<!-- section:usage:start -->", "<!-- section:usage:start -->\n### " + title + "\n\n" + image + "\n\n### Run the Example\n")
        return text.replace(old_review, rs.heading_review_marker(text))

    def test_usage_flow_is_generated_and_can_be_removed(self):
        for language in ("zh", "en"):
            p = plan(language=language)
            outline = rs.outline(p)
            self.assertIn("### " + rs.TEXT[language]["usage-flow"], outline)
            self.assertIn(rs.TEXT[language]["usage-flow-todo"], outline)
            self.assertEqual([], rs.check_text(filled(p), p))  # Entire flow subsection omitted.
            text = self.flow_draft(p)
            self.assertEqual([], rs.check_text(text, p))
            self.assertEqual([], rs.check_text(rs.strip_markers(text), p, final=True))
        self.assertNotIn("### 使用流程", rs.outline(plan(documentation=True)))

    def test_usage_flow_requires_an_image_in_the_right_place(self):
        p = plan()
        for content in ("Draw a chart here.", "[Open image](assets/usage-flow.svg)",
                        "```markdown\n![Guide](assets/usage-flow.svg)\n```",
                        "<!-- ![Guide](assets/usage-flow.svg) -->",
                        "![Guide](https://example.com/flow.svg)", "![Guide](assets/flow.txt)"):
            text = self.flow_draft(p, content)
            self.assertTrue(any("Usage Flow" in m for _, m in rs.check_text(text, p)))
        text = self.flow_draft(p)
        for changed in (text.replace("### 使用流程", "#### 使用流程"),
                        text.replace("### 使用流程", "### Earlier Section\n\nDetails.\n\n### 使用流程"),
                        text.replace("![Usage guide](assets/usage-flow.svg)", "See the image below.").replace("### Run the Example", "### Run the Example\n\n![Usage guide](assets/usage-flow.svg)")):
            self.assertTrue(any("Usage Flow" in m for _, m in rs.check_text(changed, p)))

    def test_usage_image_files_checked_at_source_and_export_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            draft, final = base / "README.draft.md", base / "README.md"
            self.call("init", "--title", "Demo", "--output", draft)
            p = rs.load_plan(rs.default_plan(draft))
            draft.write_text(self.flow_draft(p), encoding="utf-8")
            self.assertEqual(1, self.call("check", draft))
            self.assertEqual(1, self.call("finalize", draft))
            self.assertFalse(final.exists())
            asset = base / "assets/usage-flow.svg"
            asset.parent.mkdir()
            asset.write_text("", encoding="utf-8")
            self.assertEqual(1, self.call("check", draft))
            asset.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="30"><text x="5" y="20">Input to output</text></svg>', encoding="utf-8")
            self.assertEqual(0, self.call("check", draft))
            self.assertEqual(0, self.call("finalize", draft))
            elsewhere = base / "export/README.md"
            self.assertEqual(2, self.call("finalize", draft, "--output", elsewhere))
            self.assertFalse(elsewhere.exists())
            asset.unlink()
            self.assertEqual(1, self.call("check", final, "--final", "--plan", rs.default_plan(draft)))

    def test_results_default_todo_images_and_optional_removal(self):
        for language in ("zh", "en"):
            p = plan(language=language)
            title = rs.TEXT[language]["usage-results"]
            self.assertIn("### " + title, rs.outline(p))
            self.assertIn(rs.TEXT[language]["usage-results-todo"], rs.outline(p))
            self.assertEqual([], rs.check_text(filled(p), p))
            text = self.flow_draft(p)
            review = rs.heading_review_marker(text)
            text = text.replace("<!-- section:usage:end -->", "### " + title + "\n\n![Example output](assets/result.svg)\n\nIllustrative output.\n<!-- section:usage:end -->")
            text = text.replace(review, rs.heading_review_marker(text))
            self.assertEqual([], rs.check_text(text, p))
            for changed in (text.replace("![Example output](assets/result.svg)", "No image yet."),
                            text.replace("### " + title, "#### " + title),
                            text.replace("<!-- section:usage:end -->", "### Later Step\n\nDetails.\n<!-- section:usage:end -->")):
                self.assertTrue(any("Results" in m for _, m in rs.check_text(changed, p)))
            with tempfile.TemporaryDirectory() as directory:
                self.assertTrue(any("Results image is missing" in m for _, m in rs.check_text(text, p, source_dir=directory)))
        self.assertNotIn("### 结果展示", rs.outline(plan(documentation=True)))

    def test_dependencies_require_a_populated_table_in_the_right_section(self):
        for language in ("zh", "en"):
            p = plan(language=language)
            text = filled(p)
            table = "| " + " | ".join(rs.TEXT[language]["dependency-columns"]) + " |\n| --- | --- | --- |\n| Python | 3.8.10 | Run the fixture |"
            self.assertIn(table, text)
            self.assertEqual([], rs.check_text(text, p))
            for replacement in ("Python 3.8.10 is required.",
                                table.rsplit("\n", 1)[0],
                                table.replace("| Python | 3.8.10 | Run the fixture |", "| Python | | Run the fixture |"),
                                table.replace("| --- | --- | --- |", "| invalid | --- | --- |"),
                                table.replace("3.8.10", "TODO"),
                                "```markdown\n" + table + "\n```",
                                "<!--\n" + table + "\n-->"):
                changed = text.replace(table, replacement)
                self.assertTrue(any("Dependencies requires" in m for _, m in rs.check_text(changed, p)))
                self.assertTrue(any("Dependencies requires" in m for _, m in rs.check_text(rs.strip_markers(changed), p, final=True)))
            misplaced = text.replace(table, "Dependencies are described below.").replace("<!-- section:usage:end -->", table + "\n<!-- section:usage:end -->")
            self.assertTrue(any("Dependencies requires" in m for _, m in rs.check_text(misplaced, p)))
            aligned = text.replace(table, table.replace("| --- | --- | --- |", "| :--- | ---: | :---: |").replace("Run the fixture", r"Run A\|B"))
            self.assertEqual([], rs.check_text(aligned, p))

    def test_bilingual_and_license_opt_in(self):
        for lang in ("zh", "en"):
            for license_enabled in (False, True):
                p = plan(language=lang, license=license_enabled, modules=["api", "background", "tests"])
                text = filled(p)
                self.assertEqual([], rs.check_text(text, p))
                self.assertEqual(license_enabled, "## " + rs.section_title("license", lang) in text)
                if license_enabled:
                    self.assertEqual(rs.section_title("license", lang), rs.scan(text)[0][-1]["title"])

    def test_all_modules_in_canonical_order(self):
        p = plan(modules=list(reversed(rs.MODULES)), license=True)
        text = filled(p)
        self.assertEqual([], rs.check_text(text, p))
        self.assertLess(text.index("## 项目背景"), text.index("## 安装须知"))
        self.assertLess(text.index("## API"), text.index("## 项目维护"))

    def test_wrong_heading_even_with_matching_toc_is_rejected(self):
        p = plan()
        text = filled(p).replace("安装须知", "安装配置")
        self.assertTrue(any("H2 names/order" in message for _, message in rs.check_text(text, p)))

    def test_stale_missing_and_duplicate_toc(self):
        p = plan()
        text = filled(p)
        for changed in (text.replace("(#安装须知)", "(#不存在)"),
                        text.replace("- [安装须知](#安装须知)\n", ""),
                        text.replace("- [安装须知](#安装须知)", "- [安装须知](#安装须知)\n- [安装须知](#安装须知)")):
            self.assertTrue(rs.check_text(changed, p))

    def test_unselected_module_and_reordering(self):
        p = plan()
        text = filled(p)
        self.assertTrue(rs.check_text(text + "\n## API\n\nContent.\n", p))
        reordered = text.replace("## 安装须知", "## TEMP").replace("## 使用说明", "## 安装须知").replace("## TEMP", "## 使用说明")
        self.assertTrue(rs.check_text(reordered, p))

    def test_todo_and_deleted_todo_are_not_completion(self):
        p = plan()
        self.assertTrue(any("TODO" in message for _, message in rs.check_text(rs.outline(p), p)))
        empty = re.sub(r"<!-- TODO.*?-->", "", rs.outline(p))
        messages = [m for _, m in rs.check_text(empty, p)]
        self.assertTrue(any("Empty section" in m for m in messages))
        self.assertTrue(any("description" in m for m in messages))

    def test_code_and_comments_do_not_create_headings(self):
        p = plan()
        sample = "\n````markdown\n## Fake\n```\n<!-- TODO literal in example -->\n````\n<!--\n## Also fake\n-->\n"
        text = filled(p).replace("<!-- section:contributing:end -->", sample + "<!-- section:contributing:end -->")
        self.assertEqual([], rs.check_text(text, p))
        self.assertTrue(rs.check_text(text + "\n~~~\nunfinished", p))

    def test_documentation_without_contributing(self):
        p = plan(documentation=True, contributing=False, modules=["background"])
        text = filled(p)
        self.assertNotIn("## 安装须知", text)
        self.assertNotIn("## 如何贡献", text)
        self.assertEqual([], rs.check_text(text, p))

    def test_code_example_is_required(self):
        p = plan()
        text = re.sub(r"```sh.*?```", "Run the program.", filled(p), flags=re.S)
        self.assertTrue(any("code example" in m for _, m in rs.check_text(text, p)))

    def test_duplicate_anchor_from_project_title(self):
        p = plan(title="API", modules=["api"])
        text = filled(p)
        self.assertIn("[API](#api-1)", text)
        self.assertEqual([], rs.check_text(text, p))

    def test_toc_required_at_100_lines(self):
        p = plan()
        text = filled(p)
        text = re.sub(r"## 内容目录\n.*?(?=## 安装须知)", "", text, flags=re.S)
        text = re.sub(
            r"^<!-- review:heading-case:[a-f0-9]{64} -->$", rs.heading_review_marker(text), text, flags=re.M)
        self.assertEqual([], rs.check_text(text, p))
        text += "\n" * (100 - len(text.splitlines()))
        self.assertEqual(100, len(text.splitlines()))
        self.assertTrue(any("Missing required TOC" in m for _, m in rs.check_text(text, p)))

    def test_nested_toc_and_heading_levels(self):
        p = plan()
        text = filled(p)
        text = text.replace("- [安装须知](#安装须知)", "- [安装须知](#安装须知)\n  - [环境依赖](#环境依赖)")
        self.assertEqual([], rs.check_text(text, p))
        self.assertTrue(rs.check_text(text.replace("### 环境依赖", "#### 环境依赖"), p))

    def call(self, *args):
        if args[0] == "init":
            args += ("--project-language", "python", "--language-version", "3.8.10",
                     "--language-evidence", "Synthetic fixture: python --version -> Python 3.8.10",
                     "--build-evidence", "Synthetic fixture; tests not run.", "--ai", "codex",
                     "--build-status", "not-tested", "--content-scope", "standard")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return rs.main([str(a) for a in args])

    def test_three_commands_and_file_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "README.draft.md"
            target = Path(directory) / "README.md"
            self.assertEqual(0, self.call("init", "--title", "demo", "--output", draft))
            original = draft.read_bytes()
            self.assertEqual(2, self.call("init", "--title", "other", "--output", draft))
            self.assertEqual(original, draft.read_bytes())
            self.assertEqual(1, self.call("check", draft))
            self.assertEqual(1, self.call("finalize", draft))
            self.assertFalse(target.exists())
            p = rs.load_plan(rs.default_plan(draft))
            draft.write_text(filled(p), encoding="utf-8")
            before = draft.read_bytes()
            self.assertEqual(0, self.call("check", draft))
            self.assertEqual(before, draft.read_bytes())
            self.assertEqual(0, self.call("finalize", draft))
            self.assertNotIn("## 内容目录", target.read_text(encoding="utf-8"))
            self.assertNotIn("<!-- section:", target.read_text(encoding="utf-8"))
            self.assertIn("<!-- section:install:start -->", draft.read_text(encoding="utf-8"))
            self.assertEqual(before, draft.read_bytes())
            self.assertEqual(0, self.call("check", target, "--final", "--plan", rs.default_plan(draft)))
            self.assertEqual(1, self.call("check", target, "--plan", rs.default_plan(draft)))
            target.write_text("existing user file", encoding="utf-8")
            self.assertEqual(2, self.call("finalize", draft))
            self.assertEqual("existing user file", target.read_text(encoding="utf-8"))
            self.assertEqual(0, self.call("finalize", draft, "--force"))
            self.assertEqual(2, self.call("finalize", draft, "--output", draft, "--force"))

    def test_invalid_plan_and_same_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "draft.md"
            self.assertEqual(2, self.call("init", "--title", "demo", "--output", path, "--plan", path))
            self.assertFalse(path.exists())
            self.call("init", "--title", "demo", "--output", path)
            rs.default_plan(path).write_text('{"version": 999}', encoding="utf-8")
            self.assertEqual(2, self.call("check", path))

    def test_missing_mismatched_nested_and_duplicate_markers(self):
        p = plan()
        text = filled(p)
        variants = [
            text.replace("<!-- section:install:end -->", ""),
            text.replace("<!-- section:install:end -->", "<!-- section:usage:end -->"),
            text.replace("<!-- section:install:start -->", "<!-- section:install:start -->\n<!-- section:usage:start -->"),
            text + "\n<!-- section:install:start -->\nText\n<!-- section:install:end -->\n",
            text.replace("<!-- section:install:start -->", "<!-- section:install:start-->"),
            rs.strip_markers(text),
        ]
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertTrue(rs.check_text(variant, p))

    def test_section_content_cannot_escape_markers(self):
        p = plan()
        text = filled(p)
        for variant in (text.replace("<!-- section:install:start -->", "Outside content\n<!-- section:install:start -->"),
                        text.replace("<!-- section:usage:end -->", "<!-- section:usage:end -->\nOutside content")):
            self.assertTrue(any("between" in message for _, message in rs.check_text(variant, p)))
        swapped = text.replace("section:install:", "section:temp:").replace("section:usage:", "section:install:").replace("section:temp:", "section:usage:")
        self.assertTrue(any("matching H2" in message for _, message in rs.check_text(swapped, p)))

    def test_marker_examples_and_other_comments_are_preserved(self):
        p = plan()
        sample = "\n```markdown\n<!-- section:example:start -->\n<!-- TODO: literal example -->\n<!-- section:example:end -->\n```\n<!-- Keep this comment. -->\n"
        text = filled(p).replace("<!-- section:contributing:end -->", sample + "<!-- section:contributing:end -->")
        self.assertEqual([], rs.check_text(text, p))
        final = rs.strip_markers(text)
        self.assertIn(sample, final)
        self.assertNotIn("<!-- section:install:start -->", final)
        self.assertEqual([], rs.check_text(final, p, final=True))
        self.assertTrue(rs.check_text(text, p, final=True))

    def test_broken_markers_block_finalize_without_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "README.draft.md"
            target = Path(directory) / "README.md"
            self.call("init", "--title", "demo", "--output", draft)
            p = rs.load_plan(rs.default_plan(draft))
            draft.write_text(filled(p).replace("<!-- section:usage:end -->", ""), encoding="utf-8")
            target.write_text("existing user file", encoding="utf-8")
            self.assertEqual(1, self.call("finalize", draft, "--force"))
            self.assertEqual("existing user file", target.read_text(encoding="utf-8"))

    def test_install_subsections_follow_default_order_in_both_languages(self):
        for language in ("zh", "en"):
            p = plan(language=language)
            text = filled(p)
            index = 0 if language == "zh" else 1
            titles = [labels[index] for labels in rs.INSTALL_PARTS.values()]
            self.assertEqual([], rs.check_text(text, p))
            variants = [text.replace("### " + titles[0], "### Wrong Name"),
                        text.replace("### " + titles[1], ""),
                        text.replace("### " + titles[2], "#### " + titles[2]),
                        text.replace("### " + titles[0], "### TEMP").replace("### " + titles[1], "### " + titles[0]).replace("### TEMP", "### " + titles[1])]
            for changed in variants:
                self.assertTrue(any("Install H3" in m for _, m in rs.check_text(changed, p)))
                self.assertTrue(rs.check_text(rs.strip_markers(changed), p, final=True))

    def test_verification_defaults_to_present_but_may_be_removed(self):
        for language in ("zh", "en"):
            p = plan(language=language)
            index = 0 if language == "zh" else 1
            heading = "### " + rs.INSTALL_PARTS["verification"][index]
            outline = rs.outline(p)
            self.assertIn(heading, outline)
            self.assertIn(rs.INSTALL_PARTS["verification"][index + 2], outline)
            text = filled(p)
            omitted = re.sub(re.escape(heading) + r"\n.*?(?=<!-- section:install:end -->)", "", text, flags=re.S)
            omitted = omitted.replace(rs.heading_review_marker(text), rs.heading_review_marker(omitted))
            self.assertEqual([], rs.check_text(omitted, p))
            self.assertEqual([], rs.check_text(rs.strip_markers(omitted), p, final=True))
            for changed in (text.replace(heading, "### Verify Setup"),
                            text.replace(heading, "#### " + rs.INSTALL_PARTS["verification"][index]),
                            re.sub(re.escape(heading) + r"\n.*?(?=<!-- section:install:end -->)", heading + "\n\n", text, flags=re.S)):
                self.assertTrue(rs.check_text(changed, p))
            build = "### " + rs.INSTALL_PARTS["build"][index]
            swapped = text.replace(build, "### TEMP").replace(heading, build).replace("### TEMP", heading)
            self.assertTrue(any("Install H3" in m for _, m in rs.check_text(swapped, p)))

    def test_optional_data_subsections_follow_the_plan(self):
        for language in ("zh", "en"):
            for chosen in ([], ["contents"], ["models"], ["models", "contents"]):
                p = plan(language=language, data_sections=chosen)
                text = filled(p)
                self.assertEqual([], rs.check_text(text, p))
                index = 0 if language == "zh" else 1
                titles = [h["title"] for h in rs.scan(text)[0] if h["level"] == 4]
                self.assertEqual([rs.DATA_PARTS[k][index] for k in rs.data_ids(p)], titles)
        p = plan(data_sections=["contents", "models"])
        text = filled(p)
        for changed in (text.replace("#### 数据内容", "#### 其他数据"),
                        text.replace("#### 模型相关", "### 模型相关"),
                        text.replace("#### 数据内容", "#### TEMP").replace("#### 模型相关", "#### 数据内容").replace("#### TEMP", "#### 模型相关")):
            self.assertTrue(rs.check_text(changed, p))
        self.assertTrue(rs.check_text(text, plan()))

    def test_invalid_data_selection_and_documentation_exception(self):
        for p in (plan(data_sections=["unknown"]), plan(data_sections=["models", "models"]),
                  plan(documentation=True, data_sections=["models"])):
            with self.assertRaises(ValueError):
                rs.validate_plan(p)
        p = plan(documentation=True)
        self.assertNotIn("### 环境依赖", rs.outline(p))
        self.assertEqual([], rs.check_text(filled(p), p))

    def test_badges_mandatory_order_status_and_provider(self):
        for ai in ("codex", "claude"):
            for status, (message, color) in rs.BUILD_STATES.items():
                p = plan()
                p["badges"].update(ai=ai, build_status=status)
                text = filled(p)
                self.assertEqual([], rs.check_text(text, p))
                lines = rs.badge_lines(p)
                self.assertIn("language-python3.8.10-8A2BE2", lines[0])
                self.assertIn("build-" + message.replace(" ", "%20") + "-" + color, lines[1])
                self.assertIn("AIDME-v0.0.1-007EC6", lines[2])
                query = parse_qs(urlparse(lines[2][len("![AIDME]("):-1]).query)
                if ai == "claude":
                    self.assertEqual(["claude"], query["logo"])
                else:
                    data = query["logo"][0].split(",", 1)[1]
                    svg = ET.fromstring(base64.b64decode(data, validate=True))
                    self.assertEqual("Codex", svg.find("{http://www.w3.org/2000/svg}title").text)
                for changed in (text.replace(lines[0], ""), text.replace(lines[1], lines[0]),
                                text.replace("AIDME-v0.0.1", "AIDME-v1.0.0"),
                                text.replace(lines[0] + "\n" + lines[1], lines[1] + "\n" + lines[0]),
                                text.replace("img.shields.io/badge/build", "example.com/badge/build")):
                    self.assertTrue(rs.check_text(changed, p))
                    self.assertTrue(rs.check_text(rs.strip_markers(changed), p, final=True))
        with patch.object(rs, "get_version", return_value="0.0.2"):
            self.assertIn("AIDME-v0.0.2-", rs.badge_lines(plan())[2])

    def test_badge_metadata_and_shields_escaping(self):
        for key, value in (("language_version", ">=3.8"), ("language_version", "unknown"),
                           ("language_evidence", ""), ("build_evidence", "TODO"),
                           ("build_status", "success"), ("ai", "other")):
            p = plan()
            p["badges"][key] = value
            with self.assertRaises(ValueError):
                rs.validate_plan(p)
        self.assertIn("C%2B%2B", rs.badge_url("language", "C++ (GCC)12.2.0", "blue"))
        self.assertIn("a__b--c", rs.badge_url("language", "a_b-c", "blue"))
        with self.assertRaises(ValueError):
            rs.validate_plan(plan(version=1))
        with self.assertRaises(ValueError):
            rs.validate_plan(plan(modules=["badges"]))

    def test_heading_review_cannot_be_deleted_or_reused_after_changes(self):
        p = plan(language="en", title="SDK for iOS")
        text = filled(p)
        marker = rs.heading_review_marker(text)
        for changed in (text.replace(marker, ""), text.replace(marker, "<!-- review:heading-case:pending -->"),
                        text.replace(marker, marker + "\n" + marker),
                        text.replace("<!-- section:usage:end -->", "### API Reference\n\nDetails.\n<!-- section:usage:end -->")):
            self.assertTrue(any("heading capitalization" in m for _, m in rs.check_text(changed, p)))
        changed = text.replace("<!-- section:usage:end -->", "### API Reference\n\nDetails.\n<!-- section:usage:end -->")
        reviewed = changed.replace(marker, rs.heading_review_marker(changed))
        self.assertEqual([], rs.check_text(reviewed, p))
        self.assertEqual([], rs.check_text(text.replace("project data", "sample data"), p))
        sample = "\n```markdown\n<!-- review:heading-case:pending -->\n```\n"
        reviewed = reviewed.replace("<!-- section:usage:end -->", sample + "<!-- section:usage:end -->")
        self.assertEqual([], rs.check_text(reviewed, p))
        final = rs.strip_markers(reviewed)
        self.assertIn(sample, final)
        self.assertNotIn(rs.heading_review_marker(reviewed), final)
        self.assertEqual([], rs.check_text(final, p, final=True))

    def test_badge_position_and_review_block_export(self):
        p = plan()
        text = filled(p)
        block = "\n".join(rs.badge_lines(p))
        misplaced = text.replace(block, "").replace("<!-- section:usage:end -->", block + "\n<!-- section:usage:end -->")
        self.assertTrue(rs.check_text(misplaced, p))
        self.assertTrue(rs.check_text(rs.strip_markers(misplaced), p, final=True))
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "README.draft.md"
            target = Path(directory) / "README.md"
            self.call("init", "--title", "Demo", "--output", draft)
            p = rs.load_plan(rs.default_plan(draft))
            draft.write_text(filled(p).replace(rs.heading_review_marker(filled(p)), ""), encoding="utf-8")
            target.write_text("Keep existing final", encoding="utf-8")
            self.assertEqual(1, self.call("finalize", draft, "--force"))
            self.assertEqual("Keep existing final", target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
