#!/usr/bin/env python3
"""Generate and validate a GitHub Markdown README outline (Python 3.8+, stdlib).

Edit TEXT, SECTIONS, INSTALL_PARTS and DATA_PARTS for titles/prompts/order.
init creates a draft plus a JSON plan; check/finalize reuse that plan.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote, unquote, urlencode


CONTENT_SCOPES = {
    "quickstart": ("快速上手", "Quickstart", "只保留完成首次使用所需的信息与必要约束。", "Focus on first use and essential constraints."),
    "standard": ("标准使用文档", "Standard Usage", "覆盖安装、常用操作、使用流程和适用的结果展示，补充重要 FAQ。", "Cover setup, common operations, usage flow, applicable results and important FAQs."),
    "full": ("完整开发文档", "Full Developer Guide", "在标准内容上补充有依据的接口、开发、测试及维护信息；较长细节链接到专门文档。", "Extend standard usage with evidenced API, development, testing and maintenance information; link to detailed documents."),
}

# These prose constructions must be rewritten as direct facts or actions.
FORBIDDEN_PROSE = re.compile(
    r"(?:为了?|以)避免|(?:为了?|以)防止|以防|不代表|不保证|不构成|并不意味着"
    r"|\b(?:in order to avoid|to avoid|to prevent|does not represent|does not imply|not guaranteed|not a guarantee)\b", re.I)


# All displayed README titles and authoring prompts live here.
TEXT = {
    "zh": {
        "toc": "内容目录",
        "usage-flow": "使用流程",
        "usage-results": "结果展示",
        "usage-results-todo": "检查项目已有的结果图、运行截图或示意图，优先复用与当前功能相关的素材，用相对路径插入并简述图意；有比较需要且存在数据依据时可配指标表。标明实测结果或示意，不将输入样例或 AI 生成图冒充实测结果。没有合适素材时移除整个结果展示小节。",
        "usage-flow-todo": "根据项目实际使用方式绘制指导图，优先展示输入、关键操作和输出；可用操作流程图、调用或时序图、带标注的真实界面截图，截图编号须与正文步骤对应。生成仓库内图片并用相对路径插入，不能只写绘图建议或占位链接；如果实在想不出有帮助的流程图、不适合该项目或确实无法绘制，再移除整个使用流程小节，保留后续使用说明。",
        "usage-details": "先判断内容关系，为具体使用方式添加合适的三级标题和留白；顺序操作用编号步骤，并列功能用列表或便于引用的编号，参数与选项对照用表格，流程或分支按需配图。填写输入、命令或调用示例、预期结果和必要约束，图表旁保留必要说明及可复制命令；不要求每节都配图，不要把操作正文放进使用流程小节。",
        "dependency-columns": ("环境或依赖项", "版本要求", "用途说明"),
        "description": "用不足 120 个字符说明项目用途；不重复 GitHub About。",
        "banner": "插入指向仓库内图片的横幅，不加章节标题。",
        "heading-case": "AI 必须审阅全部标题的合理大小写：英文采用自然的 Title Case，保留品牌、缩写及代码标识符的正确拼写；中文不变。完成后删除本 TODO，并用 heading_review_marker() 更新审阅标记；后续修改标题须重新审阅。",
        "long-description": "补充已确认需要的详细介绍，不加章节标题。",
    },
    "en": {
        "toc": "Table of Contents",
        "usage-flow": "Usage Flow",
        "usage-results": "Results",
        "usage-results-todo": "Inspect existing project result images, runtime screenshots and illustrations. Reuse relevant assets with relative image paths and brief captions; add a metrics table when comparison is useful and supported by data. Distinguish measured results from illustrations. Do not present input samples or AI-generated images as measured results. Remove this entire subsection when no suitable assets are available.",
        "usage-flow-todo": "Draw a guide based on actual project usage, showing inputs, key actions and outputs. Choose an operation flowchart, call or sequence diagram, or an annotated real UI screenshot with numbers matching the written steps. Create an image in the repository and embed it using a relative path, not drawing advice or a placeholder link. If no helpful flow can be devised, a diagram is unsuitable for the project, or drawing is genuinely infeasible, remove this entire subsection while preserving the remaining usage instructions.",
        "usage-details": "First identify how the content relates, then use suitable H3 headings and whitespace for each usage path. Use numbered steps for sequences, bullets or reference numbers for independent features, tables for parameter and option comparisons, and diagrams for flows or branches when useful. Provide inputs, commands or API examples, expected results and essential constraints; keep necessary explanations and copyable commands beside visuals. Images are not required in every subsection. Keep these instructions outside Usage Flow.",
        "dependency-columns": ("Environment or Dependency", "Version Requirement", "Purpose"),
        "description": "Describe the project in fewer than 120 characters; do not repeat GitHub About.",
        "banner": "Add a banner referencing a local repository image, without a heading.",
        "heading-case": "AI must review capitalization of every heading: use natural English Title Case, preserve brands, acronyms and code identifiers, and leave Chinese unchanged. Remove this TODO after review and update the marker with heading_review_marker(); review again whenever headings change.",
        "long-description": "Add the requested detailed introduction, without a heading.",
    },
}

# This mapping is the source of truth for the final README section order.
# Each entry: Chinese title, English title, Chinese TODO, English TODO.
SECTIONS = {
    "security": ("安全须知", "Security", "写明已知安全约束及处理方式。", "Describe known security constraints and actions."),
    "background": ("项目背景", "Background", "说明有依据的背景、动机和相关项目。", "Explain the evidenced background, motivation, and related projects."),
    "install": ("安装须知", "Install", "填写依赖、执行位置、安装命令代码块和成功判断。", "Provide dependencies, working directory, installation commands in a code block, and success criteria."),
    "usage": ("使用说明", "Usage", "填写输入、使用代码块、预期结果和必要约束；按需提供 CLI 或导入示例。", "Provide inputs, usage code, expected results, and constraints; include CLI or import examples when applicable."),
    "faq": ("常见问题", "FAQ", "用问答补充有依据的兼容性、特殊场景和排错方法；不重复主流程或堆积免责声明。", "Use questions and answers for evidenced compatibility details, special cases and troubleshooting; avoid repeating the main workflow or adding generic disclaimers."),
    "upgrade": ("版本升级", "Upgrading", "填写版本兼容性和迁移步骤。", "Describe compatibility and migration steps."),
    "tests": ("测试验证", "Testing", "填写测试命令、环境和验证范围，不编造测试结果。", "Provide test commands, environment, and scope; do not invent results."),
    "packaging": ("打包交付", "Packaging", "填写打包命令、输入和输出文件。", "Provide packaging commands, inputs, and output files."),
    "api": ("API", "API", "描述公开接口或链接到接口文档。", "Describe the public API or link to its documentation."),
    "maintainers": ("项目维护", "Maintainers", "列出已确认的维护者及联系方式。", "List confirmed maintainers and their contact information."),
    "thanks": ("特别鸣谢", "Acknowledgements", "列出有依据的致谢及相关链接。", "Credit relevant contributions with supporting links."),
    "contributing": ("如何贡献", "Contributing", "填写已有反馈入口和贡献要求，不编造 PR 政策。", "Provide existing feedback channels and contribution requirements; do not invent PR policies."),
    "license": ("使用许可", "License", "填写用户确认的许可证标识、版权持有人和许可文件链接；无依据时先解决，不填占位说明。", "Provide the confirmed license identifier, copyright owner, and license link; resolve missing facts instead of leaving placeholders."),
}
PREAMBLE_MODULES = ("banner", "long-description")
CORE = ("install", "usage", "contributing", "license")
MODULES = PREAMBLE_MODULES + tuple(key for key in SECTIONS if key not in CORE)

# Default Install H3s; verification may be removed when unnecessary or infeasible.
INSTALL_PARTS = {
    "dependencies": ("环境依赖", "Dependencies", "用表格数据行填写系统、运行环境、工具链及必要的版本要求和用途；未注明版本可用 —，不推断兼容范围。", "Fill table rows with operating systems, runtimes, toolchains, necessary version requirements and purposes; use an em dash for unspecified versions without inferring compatibility."),
    "data": ("数据准备", "Data Preparation", "说明数据和模型的来源、格式、存放位置；无需额外数据时明确说明。", "Describe data/model sources, formats, and locations; explicitly state if no extra data is needed."),
    "build": ("源码编译", "Building from Source", "填写源码获取、执行位置、编译或启动命令代码块和成功判断；无需编译时说明并给出实际安装或启动方式。", "Provide source retrieval, working directory, build/start commands and success criteria; if compilation is unnecessary, explain and show the actual setup/start procedure."),
    "verification": ("安装验证", "Installation Verification", "填写安装后的验证方法、命令、预期结果和通过标准；如果无需验证或确实无法验证，移除整个安装验证小节。尚未实际运行验证不等于无法提供验证方法，不编造已验证结果。", "Provide post-installation verification steps, commands, expected results and pass criteria; remove this entire subsection if verification is unnecessary or genuinely infeasible. Not having run verification does not mean no verification procedure can be provided; do not invent verified results."),
}
DATA_PARTS = {
    "contents": ("数据内容", "Data Contents", "填写输入数据、示例文件、格式、来源和存放位置。", "Describe input data, example files, formats, sources, and locations."),
    "models": ("模型相关", "Model Resources", "填写模型、权重、词表等资源的来源、版本兼容性和存放位置。", "Describe model, weight, and vocabulary sources, version compatibility, and locations."),
}


def get_version():
    """AIDME generator version; independent of the documented project's version."""
    return "0.0.1"


# User-provided Codex logo, kept as a data URI so no local image is required.
CODEX_LOGO_BASE64 = (
    'PHN2ZyBmaWxsPSIjRkZGRkZGIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGhlaWdodD0iMjQiIHN0eWxlPSJmbGV4Om5vbmU7bGluZS1oZWlnaHQ6MSIgdmlld0JveD0iMCAwIDI0IDI0IiB3aWR0aD0iMjQiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PHRpdGxlPkNvZGV4PC90aXRsZT48cGF0aCBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik04LjA4Ni40NTdhNi4xMDUgNi4xMDUgMCAwMTMuMDQ2LS40MTVjMS4zMzMuMTUzIDIuNTIxLjcyIDMuNTY0IDEuN2EuMTE3LjExNyAwIDAwLjEwNy4wMjljMS40MDgtLjM0NiAyLjc2Mi0uMjI0IDQuMDYxLjM2NmwuMDYzLjAzLjE1NC4wNzZjMS4zNTcuNzAzIDIuMzMgMS43NyAyLjkxOCAzLjE5OC4yNzguNjc5LjQxOCAxLjM4OC40MjEgMi4xMjZhNS42NTUgNS42NTUgMCAwMS0uMTggMS42MzEuMTY3LjE2NyAwIDAwLjA0LjE1NSA1Ljk4MiA1Ljk4MiAwIDAxMS41NzggMi44OTFjLjM4NSAxLjkwMS0uMDEgMy42MTUtMS4xODMgNS4xNGwtLjE4Mi4yMmE2LjA2MyA2LjA2MyAwIDAxLTIuOTM0IDEuODUxLjE2Mi4xNjIgMCAwMC0uMTA4LjEwMmMtLjI1NS43MzYtLjUxMSAxLjM2NC0uOTg3IDEuOTkyLTEuMTk5IDEuNTgyLTIuOTYyIDIuNDYyLTQuOTQ4IDIuNDUxLTEuNTgzLS4wMDgtMi45ODYtLjU4Ny00LjIxLTEuNzM2YS4xNDUuMTQ1IDAgMDAtLjE0LS4wMzJjLS41MTguMTY3LTEuMDQuMTkxLTEuNjA0LjE4NWE1LjkyNCA1LjkyNCAwIDAxLTIuNTk1LS42MjIgNi4wNTggNi4wNTggMCAwMS0yLjE0Ni0xLjc4MWMtLjIwMy0uMjY5LS40MDQtLjUyMi0uNTUxLS44MjFhNy43NCA3Ljc0IDAgMDEtLjQ5NS0xLjI4MyA2LjExIDYuMTEgMCAwMS0uMDE3LTMuMDY0LjE2Ni4xNjYgMCAwMC4wMDgtLjA3NC4xMTUuMTE1IDAgMDAtLjAzNy0uMDY0IDUuOTU4IDUuOTU4IDAgMDEtMS4zOC0yLjIwMiA1LjE5NiA1LjE5NiAwIDAxLS4zMzMtMS41ODkgNi45MTUgNi45MTUgMCAwMS4xODgtMi4xMzJjLjQ1LTEuNDg0IDEuMzA5LTIuNjQ4IDIuNTc3LTMuNDkzLjI4Mi0uMTg4LjU1LS4zMzQuODAyLS40MzguMjg2LS4xMi41NzMtLjIyLjg2MS0uMzA0YS4xMjkuMTI5IDAgMDAuMDg3LS4wODdBNi4wMTYgNi4wMTYgMCAwMTUuNjM1IDIuMzFDNi4zMTUgMS40NjQgNy4xMzIuODQ2IDguMDg2LjQ1N3ptLS44MDQgNy44NWEuODQ4Ljg0OCAwIDAwLTEuNDczLjg0MmwxLjY5NCAyLjk2NS0xLjY4OCAyLjg0OGEuODQ5Ljg0OSAwIDAwMS40Ni44NjRsMS45NC0zLjI3MmEuODQ5Ljg0OSAwIDAwLjAwNy0uODU0bC0xLjk0LTMuMzkzem01LjQ0NiA2LjI0YS44NDkuODQ5IDAgMDAwIDEuNjk1aDQuODQ4YS44NDkuODQ5IDAgMDAwLTEuNjk2aC00Ljg0OHoiPjwvcGF0aD48L3N2Zz4='
)
BUILD_STATES = {
    "passing": ("passing", "brightgreen"),
    "failed": ("failed", "darkred"),
    "not-tested": ("not tested", "lightgrey"),
}
HEADING_REVIEW = re.compile(r"^<!-- review:heading-case:(?:pending|[a-f0-9]{64}) -->$")


def badge_url(label, message, color):
    # Shields treats single dashes as separators and underscores as spaces.
    def escape(value):
        return quote(value.replace("_", "__").replace("-", "--"), safe="")
    return "https://img.shields.io/badge/{}-{}-{}".format(escape(label), escape(message), color)


def badge_lines(plan):
    badges = plan["badges"]
    language = badge_url("language", badges["language"] + badges["language_version"], "8A2BE2")
    message, color = BUILD_STATES[badges["build_status"]]
    build = badge_url("build", message, color)
    options = {"style": "flat"}
    if badges["ai"] == "claude":
        options.update(logo="claude", logoColor="white", labelColor="555555")
    else:
        options.update(labelColor="555555", logo="data:image/svg+xml;base64," + CODEX_LOGO_BASE64)
    generator = badge_url("AIDME", "v" + get_version(), "007EC6") + "?" + urlencode(options, quote_via=quote)
    return ["![Language]({})".format(language), "![Build]({})".format(build),
            "![AIDME]({})".format(generator)]


def heading_review_marker(text):
    """Receipt for headings reviewed by AI, NOT an automatic capitalization judge."""
    headings = [(h["level"], h["title"]) for h in scan(text)[0]]
    digest = hashlib.sha256(json.dumps(headings, ensure_ascii=False).encode("utf-8")).hexdigest()
    return "<!-- review:heading-case:" + digest + " -->"


def data_ids(plan):
    return [key for key in DATA_PARTS if key in plan.get("data_sections", [])]


def install_outline(plan):
    language = 0 if plan["language"] == "zh" else 1
    parts = ["<!-- section:install:start -->"]
    for key, labels in INSTALL_PARTS.items():
        parts.append("### " + labels[language])
        if key == "dependencies":
            columns = TEXT[plan["language"]]["dependency-columns"]
            parts.append("| " + " | ".join(columns) + " |\n| " + " | ".join("---" for _ in columns) + " |\n<!-- TODO: " + labels[language + 2] + " -->")
            continue
        if key == "data" and data_ids(plan):
            for data_key in data_ids(plan):
                labels = DATA_PARTS[data_key]
                parts.extend(["#### " + labels[language], "<!-- TODO: " + labels[language + 2] + " -->"])
        else:
            parts.append("<!-- TODO: " + labels[language + 2] + " -->")
    parts.append("<!-- section:install:end -->")
    return "\n\n".join(parts)


def usage_outline(plan):
    labels = TEXT[plan["language"]]
    return "\n\n".join(["<!-- section:usage:start -->", "### " + labels["usage-flow"],
                          "<!-- TODO: " + labels["usage-flow-todo"] + " -->",
                          "<!-- TODO: " + labels["usage-details"] + " -->",
                          "### " + labels["usage-results"],
                          "<!-- TODO: " + labels["usage-results-todo"] + " -->",
                          "<!-- section:usage:end -->"])


def section_title(key, language):
    return SECTIONS[key][0 if language == "zh" else 1]


def section_ids(plan):
    selected = set(plan["modules"])
    if not plan["documentation"]:
        selected.update(("install", "usage"))
    if plan["contributing"]:
        selected.add("contributing")
    if plan["license"]:
        selected.add("license")
    return [key for key in SECTIONS if key in selected]


def slug(title):
    # GitHub-style fragments for plain-text headings in the generated outline.
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def unique_anchor(title, used):
    base = slug(title)
    anchor, suffix = base, 0
    while anchor in used:
        suffix += 1
        anchor = "{}-{}".format(base, suffix)
    used.add(anchor)
    return anchor


def default_plan(path):
    return path.with_suffix(".structure.json")


def validate_plan(plan):
    required = {"version", "language", "title", "modules", "documentation", "contributing", "license", "toc", "badges"}
    if not isinstance(plan, dict) or not required <= set(plan) or set(plan) - required - {"data_sections", "content_scope"} or plan["version"] != 2:
        raise ValueError("Invalid plan schema; regenerate with init (schema 2 requires badges and heading review).")
    if "content_scope" in plan and (not isinstance(plan["content_scope"], str) or plan["content_scope"] not in CONTENT_SCOPES):
        raise ValueError("Invalid content scope; use quickstart, standard or full.")
    badges = plan["badges"]
    badge_keys = {"language", "language_version", "language_evidence", "build_status", "build_evidence", "ai"}
    if not isinstance(badges, dict) or set(badges) != badge_keys:
        raise ValueError("Invalid badges configuration.")
    for key in badge_keys:
        value = badges[key]
        if not isinstance(value, str) or not value.strip() or value != value.strip() or any(c in value for c in "\r\n"):
            raise ValueError("Badge values/evidence must be nonempty single-line strings: " + key)
        if re.search(r"\b(?:TODO|TBD|FIXME|unknown)\b|待确认|待补充", value, re.I):
            raise ValueError("Unverified badge metadata: " + key)
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9+#._ -]*", badges["language"]):
        raise ValueError("Use a plain language/toolchain name, for example python or C++ (GCC).")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9A-Za-z]+)*(?:[-+][0-9A-Za-z.-]+)?", badges["language_version"]):
        raise ValueError("Use an exact observed language/runtime/compiler version, not a range or guess.")
    if badges["build_status"] not in BUILD_STATES or badges["ai"] not in ("codex", "claude"):
        raise ValueError("Invalid build status or AI provider.")
    if plan["language"] not in TEXT or plan["toc"] not in ("always", "auto"):
        raise ValueError("Invalid language or TOC policy.")
    title = plan["title"]
    if not isinstance(title, str) or not title.strip() or title != title.strip() or any(c in title for c in "\r\n"):
        raise ValueError("Project title must be nonempty, on one line, without outer whitespace.")
    if not isinstance(plan["modules"], list) or any(not isinstance(x, str) or x not in MODULES for x in plan["modules"]):
        raise ValueError("Unknown optional module in plan.")
    if len(set(plan["modules"])) != len(plan["modules"]):
        raise ValueError("Duplicate optional modules.")
    if any(type(plan[key]) is not bool for key in ("documentation", "contributing", "license")):
        raise ValueError("Plan feature switches must be booleans.")
    data_sections = plan.get("data_sections", [])
    if not isinstance(data_sections, list) or any(not isinstance(x, str) or x not in DATA_PARTS for x in data_sections):
        raise ValueError("Unknown data preparation subsection.")
    if len(set(data_sections)) != len(data_sections):
        raise ValueError("Duplicate data preparation subsections.")
    if plan["documentation"] and data_sections:
        raise ValueError("Data subsections require Install; do not combine with --documentation.")
    titles = [TEXT[plan["language"]]["toc"]] + [section_title(k, plan["language"]) for k in section_ids(plan)]
    if len(set(map(slug, titles))) != len(titles) or any(not slug(t) for t in titles):
        raise ValueError("Section names produce empty or conflicting anchors; edit the Python mapping.")


def load_plan(path):
    plan = json.loads(path.read_text(encoding="utf-8-sig"))
    validate_plan(plan)
    return plan


def todo(key, prompt):
    return "<!-- section:{0}:start -->\n<!-- TODO: {1} -->\n<!-- section:{0}:end -->".format(key, prompt)


def outline(plan):
    lang = plan["language"]
    labels = TEXT[lang]
    parts = ["# " + plan["title"], "<!-- TODO: " + labels["heading-case"] + " -->",
             "<!-- review:heading-case:pending -->"]
    if "banner" in plan["modules"]:
        parts.append(todo("banner", labels["banner"]))
    parts.append("<!-- section:badges:start -->\n" + "\n".join(badge_lines(plan)) + "\n<!-- section:badges:end -->")
    parts.append(todo("description", labels["description"]))
    if "long-description" in plan["modules"]:
        parts.append(todo("long-description", labels["long-description"]))
    ids = section_ids(plan)
    # Keep a TOC in the draft; auto may omit it at finalization when <100 lines.
    if ids:
        parts.append("## " + labels["toc"])
        used = set()
        unique_anchor(plan["title"], used)
        unique_anchor(labels["toc"], used)
        parts.append("\n".join("- [{0}](#{1})".format(section_title(k, lang), unique_anchor(section_title(k, lang), used)) for k in ids))
    for key in ids:
        parts.append("## " + section_title(key, lang))
        if key == "install":
            parts.append(install_outline(plan))
        elif key == "usage":
            parts.append(usage_outline(plan))
        else:
            parts.append(todo(key, SECTIONS[key][2 if lang == "zh" else 3]))
    return "\n\n".join(parts) + "\n"


def scan(text):
    """Return headings, visible lines, fenced-code lines, and errors.

    This intentionally supports ATX Markdown headings (#), not HTML/Setext
    headings. Comments and fenced/indented code cannot create fake headings.
    """
    lines = text.splitlines()
    visible = [""] * len(lines)
    code_lines = set()
    headings, errors = [], []
    fence = None
    comment = False
    used = set()
    for i, raw in enumerate(lines):
        if fence:
            code_lines.add(i)
            visible[i] = raw
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) + "{" + str(fence[1]) + r",}\s*", raw):
                fence = None
            continue
        # Ignore HTML comments, retaining any Markdown before/after a comment.
        rest, clean = raw, ""
        while rest:
            if comment:
                end = rest.find("-->")
                if end < 0:
                    break
                comment, rest = False, rest[end + 3:]
            else:
                start = rest.find("<!--")
                if start < 0:
                    clean += rest
                    break
                clean += rest[:start]
                comment, rest = True, rest[start + 4:]
        visible[i] = clean
        if re.search(r"<!--\s*TODO\b", raw, re.I) or re.match(r"\s*(?:TODO|TBD|FIXME)\s*[:：]", raw):
            errors.append((i + 1, "Unfilled TODO/placeholder; replace it with verified content."))
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", clean)
        if opening:
            marker, info = opening.groups()
            if marker[0] != "`" or "`" not in info:
                fence = (marker[0], len(marker), i + 1)
                code_lines.add(i)
                continue
        if clean.startswith(("    ", "\t")):
            code_lines.add(i)
            continue
        match = re.match(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?)|[ \t]*)$", clean)
        if match:
            level = len(match.group(1))
            title = re.sub(r"\s+#+\s*$", "", match.group(2) or "").strip()
            anchor = unique_anchor(title, used)
            headings.append({"level": level, "title": title, "line": i + 1, "anchor": anchor})
        elif re.fullmatch(r" {0,3}(?:=+|-+)\s*", clean) and i and visible[i - 1].strip() and i - 1 not in code_lines:
            errors.append((i + 1, "Use ATX headings (#, ##, ###), not Setext headings."))
    if fence:
        errors.append((fence[2], "Unclosed fenced code block."))
    if comment:
        errors.append((len(lines), "Unclosed HTML comment."))
    return headings, visible, code_lines, errors


MARKER = re.compile(r"^<!-- section:([a-z][a-z0-9-]*):(start|end) -->$")


def marker_ids(plan):
    return ((["banner"] if "banner" in plan["modules"] else []) + ["badges"]
            + ["description"]
            + (["long-description"] if "long-description" in plan["modules"] else [])
            + section_ids(plan))


def check_markers(text, plan, headings, visible, code_lines, final=False):
    errors, events, ranges = [], [], {}
    active = None
    for i, raw in enumerate(text.splitlines()):
        if i in code_lines or "<!-- section:" not in raw:
            continue
        match = MARKER.fullmatch(raw)
        if final:
            errors.append((i + 1, "Final README must not contain section markers."))
            continue
        if not match:
            errors.append((i + 1, "Malformed section marker; keep the generated marker on its own line."))
            continue
        key, edge = match.groups()
        events.append((key, edge))
        if edge == "start":
            if active is not None:
                errors.append((i + 1, "Nested section markers are not allowed."))
            active = (key, i)
        elif active is None or active[0] != key:
            errors.append((i + 1, "Section end does not match its start: " + key))
        else:
            if key in ranges:
                errors.append((i + 1, "Duplicate section marker: " + key))
            ranges[key] = (active[1], i)
            active = None
    if final:
        return errors
    if active:
        errors.append((active[1] + 1, "Missing section end: " + active[0]))
    expected_ids = marker_ids(plan)
    expected_events = [(key, edge) for key in expected_ids for edge in ("start", "end")]
    if events != expected_events:
        errors.append((1, "Section markers must be paired exactly once in order: " + ", ".join(expected_ids)))
    h1 = next((h for h in headings if h["level"] == 1), None)
    h2 = [h for h in headings if h["level"] == 2]
    for key, (start, end) in ranges.items():
        if not any(line.strip() for line in visible[start + 1:end]):
            errors.append((start + 1, "Empty marked content: " + key))
        if key in section_ids(plan):
            heading = next((h for h in h2 if h["title"] == section_title(key, plan["language"])), None)
            if heading is None:
                continue
            boundary = next((h["line"] - 1 for h in h2 if h["line"] > heading["line"]), len(visible))
            if not (heading["line"] <= start < end < boundary):
                errors.append((start + 1, "Section markers must stay within their matching H2: " + key))
            elif any(s.strip() for s in visible[heading["line"]:start] + visible[end + 1:boundary]):
                errors.append((start + 1, "Put all section content between its start/end markers: " + key))
        elif key in expected_ids and h1:
            boundary = h2[0]["line"] - 1 if h2 else len(visible)
            if not (h1["line"] <= start < end < boundary):
                errors.append((start + 1, "Introductory markers must precede the first H2: " + key))
    return errors


def strip_markers(text):
    """Remove editing markers only, preserving identical text inside code examples."""
    _, _, code_lines, _ = scan(text)
    return "".join(line for i, line in enumerate(text.splitlines(keepends=True))
                   if i in code_lines or not (MARKER.fullmatch(line.rstrip("\r\n"))
                                              or HEADING_REVIEW.fullmatch(line.rstrip("\r\n"))))


def check_authoring_requirements(text, plan, headings, visible, code_lines, final):
    errors = []
    review = [(i + 1, line) for i, line in enumerate(text.splitlines())
              if i not in code_lines and "<!-- review:heading-case:" in line]
    if final:
        if review:
            errors.append((review[0][0], "Final README must not contain heading review markers."))
    elif len(review) != 1 or review[0][1] != heading_review_marker(text):
        errors.append((review[0][0] if review else 1,
                       "AI must review heading capitalization and replace the pending/stale heading review marker with heading_review_marker(text)."))
    expected = badge_lines(plan)
    actual = [(i + 1, line.strip()) for i, line in enumerate(visible)
              if i not in code_lines and "img.shields.io" in line]
    if [line for _, line in actual] != expected:
        errors.append((actual[0][0] if actual else 1,
                       "Required Shields badges must match the plan exactly: language, build, AIDME (one per line)."))
    elif headings:
        first_h2 = next((h["line"] for h in headings if h["level"] == 2), len(visible) + 1)
        if not (headings[0]["line"] < actual[0][0] and actual[-1][0] < first_h2):
            errors.append((actual[0][0], "Badges must follow the project title/banner and precede the description."))
        before_badges = visible[headings[0]["line"]:actual[0][0] - 1]
        if any(line.strip() and not re.match(r"^\s*(?:!\[|\[!\[)", line) for line in before_badges):
            errors.append((actual[0][0], "Badges must precede the short description."))
        if not final:
            lines = text.splitlines()
            start, end = "<!-- section:badges:start -->", "<!-- section:badges:end -->"
            if start in lines and end in lines and not (lines.index(start) + 1 < actual[0][0] <= actual[-1][0] < lines.index(end) + 1):
                errors.append((actual[0][0], "Keep generated badges inside the badges markers."))
    return errors


def has_dependency_table(visible, code_lines, start, end):
    """Recognize a populated Markdown pipe table, excluding comments and code."""
    def cells(line):
        line = line.strip()
        if "|" not in line:
            return []
        if line.startswith("|"):
            line = line[1:]
        if line.endswith("|") and not line.endswith("\\|"):
            line = line[:-1]
        return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)]

    for i in range(start, end - 2):
        if any(j in code_lines for j in (i, i + 1, i + 2)):
            continue
        header, separator, row = [cells(visible[j]) for j in (i, i + 1, i + 2)]
        if len(header) < 2 or not all(header) or len(separator) != len(header) or len(row) != len(header):
            continue
        if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in separator):
            continue
        if all(row) and not any(re.fullmatch(r":?-{3,}:?", cell) or re.search(
                r"\b(?:TODO|TBD|FIXME)\b|待填写|待补充", cell, re.I) for cell in row):
            return True
    return False


def check_usage_image_section(plan, headings, visible, code_lines, key, source_dir=None):
    errors = []
    title = TEXT[plan["language"]][key]
    label = TEXT["en"][key]
    flow = [h for h in headings if h["title"] == title]
    if not flow:
        return errors  # AI decides whether the subsection's omission condition applies.
    usage = next((h for h in headings if h["level"] == 2 and h["title"] == section_title("usage", plan["language"])), None)
    if usage is None:
        return [(flow[0]["line"], label + " must be within Usage.")]
    end = next((h["line"] for h in headings if h["level"] == 2 and h["line"] > usage["line"]), len(visible) + 1)
    subheads = [h for h in headings if usage["line"] < h["line"] < end]
    h3 = [h for h in subheads if h["level"] == 3]
    position = "first" if key == "usage-flow" else "last"
    edge = (subheads[0] if subheads else None) if position == "first" else (h3[-1] if h3 else None)
    if len(flow) != 1 or flow[0]["level"] != 3 or edge != flow[0]:
        return [(flow[0]["line"], label + " must be the " + position + " H3 within Usage, exactly once.")]
    guide = flow[0]
    stop = next((h["line"] - 1 for h in subheads if h["line"] > guide["line"] and h["level"] <= 3), end - 1)
    pictures = []
    for i in range(guide["line"], stop):
        if i in code_lines:
            continue
        for match in re.finditer(r"!\[([^\]\n]+)\]\((?:<([^>\n]+)>|([^\s)]+))\)", visible[i]):
            pictures.append((i + 1, unquote(match.group(2) or match.group(3))))
    if not pictures:
        return [(guide["line"], label + " requires an embedded local image; complete it or remove the entire subsection under the documented omission condition.")]
    for line, target in pictures:
        path = Path(target)
        if (path.is_absolute() or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target)
                or target.startswith(("/", "\\")) or "\\" in target
                or path.suffix.lower() not in (".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif")):
            errors.append((line, label + " images must use relative repository image paths with forward slashes."))
        elif source_dir is not None:
            image = Path(source_dir) / path
            if not image.is_file() or image.stat().st_size == 0:
                errors.append((line, label + " image is missing or empty: " + target))
    return errors


def check_text(text, plan, final=False, source_dir=None):
    validate_plan(plan)
    headings, visible, code_lines, errors = scan(text)
    for i, line in enumerate(visible):
        if i in code_lines:
            continue
        prose = re.sub(r"(`+).*?\1", "", line)
        match = FORBIDDEN_PROSE.search(prose)
        if match:
            errors.append((i + 1, "Forbidden prose construction: " + match.group(0) + "; state the fact or required action directly."))
    errors.extend(check_markers(text, plan, headings, visible, code_lines, final))
    errors.extend(check_authoring_requirements(text, plan, headings, visible, code_lines, final))
    for key in ("usage-flow", "usage-results"):
        errors.extend(check_usage_image_section(plan, headings, visible, code_lines, key, source_dir))
    h1 = [h for h in headings if h["level"] == 1]
    if len(h1) != 1 or h1[0]["title"] != plan["title"]:
        errors.append((1, "Expected exactly one H1: # " + plan["title"]))
    if not headings or headings[0]["level"] != 1:
        errors.append((1, "The first heading must be the project title."))
    h2 = [h for h in headings if h["level"] == 2]
    toc_title = TEXT[plan["language"]]["toc"]
    toc = [h for h in h2 if h["title"] == toc_title]
    expected = [section_title(k, plan["language"]) for k in section_ids(plan)]
    actual = [h["title"] for h in h2 if h["title"] != toc_title]
    if actual != expected:
        errors.append((h2[0]["line"] if h2 else 1, "H2 names/order must be: " + " -> ".join(expected)))
    if "install" in section_ids(plan):
        language = 0 if plan["language"] == "zh" else 1
        install = next((h for h in h2 if h["title"] == section_title("install", plan["language"])), None)
        if install:
            boundary = next((h["line"] for h in h2 if h["line"] > install["line"]), len(visible) + 1)
            subheads = [h for h in headings if install["line"] < h["line"] < boundary]
            required_h3 = [labels[language] for labels in INSTALL_PARTS.values()]
            without_verification = [labels[language] for key, labels in INSTALL_PARTS.items() if key != "verification"]
            if [h["title"] for h in subheads if h["level"] == 3] not in (required_h3, without_verification):
                errors.append((install["line"], "Install H3 names/order must be: " + " -> ".join(required_h3) + "; verification may be omitted when unnecessary or infeasible."))
            for h in subheads:
                if h["title"] == INSTALL_PARTS["verification"][language] and h["level"] != 3:
                    errors.append((h["line"], "Installation Verification must be H3 after Building from Source."))
            dependencies = next((h for h in subheads if h["level"] == 3 and h["title"] == INSTALL_PARTS["dependencies"][language]), None)
            if dependencies:
                end = next((h["line"] - 1 for h in subheads if h["level"] == 3 and h["line"] > dependencies["line"]), boundary - 1)
                if not has_dependency_table(visible, code_lines, dependencies["line"], end):
                    errors.append((dependencies["line"], "Dependencies requires a Markdown table with a header, separator and at least one nonempty data row."))
            data = next((h for h in subheads if h["level"] == 3 and h["title"] == INSTALL_PARTS["data"][language]), None)
            if data:
                end = next((h["line"] for h in subheads if h["level"] == 3 and h["line"] > data["line"]), boundary)
                expected_h4 = [DATA_PARTS[key][language] for key in data_ids(plan)]
                actual_h4 = [h["title"] for h in subheads if data["line"] < h["line"] < end and h["level"] == 4]
                if actual_h4 != expected_h4:
                    errors.append((data["line"], "Data Preparation H4 names/order must match --data-sections: " + ", ".join(expected_h4)))
                known_data_titles = {labels[language] for labels in DATA_PARTS.values()}
                for h in subheads:
                    if h["title"] in known_data_titles and not (h["level"] == 4 and data["line"] < h["line"] < end):
                        errors.append((h["line"], "Data subsection must be H4 under Data Preparation: " + h["title"]))
    for key in ("install", "usage"):
        if key not in section_ids(plan):
            continue
        heading = next((h for h in h2 if h["title"] == section_title(key, plan["language"])), None)
        if heading:
            end = next((h["line"] - 1 for h in h2 if h["line"] > heading["line"]), len(visible))
            if not any(i in code_lines and visible[i].strip() and not re.match(r"^\s*(`{3,}|~{3,})", visible[i])
                       for i in range(heading["line"], end)):
                errors.append((heading["line"], "Install/Usage requires a nonempty code example."))
    if len(toc) > 1 or (toc and h2[0] != toc[0]):
        errors.append((toc[0]["line"], "TOC must appear once, before all content sections."))
    if expected and not toc and (plan["toc"] == "always" or len(text.splitlines()) >= 100):
        errors.append((1, "Missing required TOC: " + toc_title))
    # Require actual body content; removing a TODO alone cannot make a section pass.
    for index, heading in enumerate(headings):
        if heading["level"] == 1 or heading in toc:
            continue
        end = next((h["line"] - 1 for h in headings[index + 1:] if h["level"] <= heading["level"]), len(visible))
        body = visible[heading["line"]:end]
        meaningful = [s for s in body if s.strip() and not re.match(r"^\s*(?:#{1,6}\s|`{3,}|~{3,})", s)]
        if not meaningful:
            errors.append((heading["line"], "Empty section: " + heading["title"]))
        if index and heading["level"] > headings[index - 1]["level"] + 1:
            errors.append((heading["line"], "Heading level skips a level."))
    if h1:
        end = h2[0]["line"] - 1 if h2 else len(visible)
        candidates = [(i, visible[i].strip()) for i in range(h1[0]["line"], end)
                      if visible[i].strip() and i not in code_lines and not re.match(r"^\s*(?:!\[|\[!\[)", visible[i])]
        if not candidates:
            errors.append((h1[0]["line"] + 1, "Missing short description."))
        elif len(candidates[0][1]) >= 120 or candidates[0][1].startswith((">", "#")):
            errors.append((candidates[0][0] + 1, "Short description must be plain text under 120 characters."))
    if toc:
        start = toc[0]["line"]
        end = next((h["line"] - 1 for h in h2 if h["line"] > start), len(visible))
        entries = []
        for i in range(start, end):
            if not visible[i].strip():
                continue
            match = re.fullmatch(r"\s*[-*+]\s+\[([^\]]+)\]\(#([^\s)]+)\)\s*", visible[i])
            if not match:
                errors.append((i + 1, "TOC entries must be '- [Heading](#anchor)'."))
            else:
                entries.append((match.group(1), unquote(match.group(2)), i + 1))
        targets = {h["anchor"]: h for h in headings if h["line"] > start}
        matched = []
        for label, anchor, line in entries:
            target = targets.get(anchor)
            if target is None or label != target["title"]:
                errors.append((line, "TOC label/anchor does not match a following heading: " + label))
            else:
                matched.append(target)
        if [h["title"] for h in matched if h["level"] == 2] != expected:
            errors.append((start, "TOC must cover each content H2 exactly once, in order."))
        numbers = [h["line"] for h in matched]
        if numbers != sorted(set(numbers)):
            errors.append((start, "TOC contains duplicate or out-of-order entries."))
    all_anchors = {h["anchor"] for h in headings}
    for i, line in enumerate(visible):
        if i in code_lines:
            continue
        for anchor in re.findall(r"\]\(#([^\s)]+)\)", line):
            if unquote(anchor) not in all_anchors:
                errors.append((i + 1, "Unknown internal heading anchor: #" + anchor))
    return errors


def write_file(path, content, force=False):
    """Default exclusive create; explicit overwrite uses atomic replacement."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not force:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        return
    fd, temp_name = tempfile.mkstemp(prefix=".readme-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        os.replace(temp_name, str(path))
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def parser():
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Create an outline with TODOs and a reusable structure plan.")
    init.add_argument("--title", required=True, help="Project display title with AI-reviewed capitalization.")
    init.add_argument("--content-scope", choices=tuple(CONTENT_SCOPES), required=True, help="README content scope explicitly selected by the user.")
    init.add_argument("--project-language", required=True, help="Verified main language/toolchain, e.g. python or C++ (GCC).")
    init.add_argument("--language-version", required=True, help="Exact observed runtime/compiler version.")
    init.add_argument("--language-evidence", required=True, help="Project environment, version command/output or relevant CI log reference.")
    init.add_argument("--build-status", choices=tuple(BUILD_STATES), required=True, help="Confirm with the user before generation; do not rerun project tests when they confirm passing.")
    init.add_argument("--build-evidence", required=True, help="Project tests: command, environment, revision and result; or reason not tested.")
    init.add_argument("--ai", choices=("codex", "claude"), required=True, help="Actual README authoring agent; selects the AIDME logo.")
    init.add_argument("--language", "--lang", choices=tuple(TEXT), default="zh")
    init.add_argument("--modules", nargs="*", choices=MODULES, default=[], help="Optional modules already chosen by the user.")
    init.add_argument("--data-sections", nargs="*", choices=tuple(DATA_PARTS), default=[], help="Optional H4s under Data Preparation: contents, models (fixed order).")
    init.add_argument("--license", action="store_true", help="Include License only after the user's choice and verification of license facts.")
    init.add_argument("--documentation", action="store_true", help="Pure documentation repository: omit Install and Usage.")
    init.add_argument("--no-contributing", action="store_true", help="Omit Contributing when no contribution information or feedback channel exists.")
    init.add_argument("--toc", choices=("always", "auto"), default="auto")
    init.add_argument("--output", type=Path, default=Path("README.draft.md"))
    init.add_argument("--plan", type=Path, help="Default: <output stem>.structure.json")
    for name in ("check", "finalize"):
        command = commands.add_parser(name, help="Validate without edits." if name == "check" else "Validate and export a final README.")
        command.add_argument("source", type=Path)
        command.add_argument("--plan", type=Path, help="Default: <source stem>.structure.json")
        if name == "check":
            command.add_argument("--final", action="store_true", help="Check an exported README without editing markers; default checks a marked draft.")
        if name == "finalize":
            command.add_argument("--output", type=Path, help="Default: README.md beside source.")
            command.add_argument("--force", action="store_true", help="Explicitly allow replacement of an existing destination; source is never overwritten.")
    return root


def run(args):
    if args.command == "init":
        plan = {"version": 2, "title": args.title, "language": args.language,
                "modules": args.modules, "license": args.license,
                "documentation": args.documentation, "contributing": not args.no_contributing, "toc": args.toc,
                "data_sections": args.data_sections, "content_scope": args.content_scope,
                "badges": {"language": args.project_language, "language_version": args.language_version,
                           "language_evidence": args.language_evidence, "build_status": args.build_status,
                           "build_evidence": args.build_evidence, "ai": args.ai}}
        validate_plan(plan)
        plan_path = args.plan or default_plan(args.output)
        if plan_path.resolve() == args.output.resolve():
            raise ValueError("Draft and plan paths must differ.")
        if args.output.exists() or plan_path.exists():
            raise ValueError("Draft or plan already exists; choose new paths. init never overwrites files.")
        write_file(plan_path, json.dumps(plan, ensure_ascii=False, indent=2) + "\n")
        try:
            write_file(args.output, outline(plan))
        except OSError:
            plan_path.unlink()
            raise
        print("CREATED {}\nPLAN {}\nFill every TODO, then run check.".format(args.output, plan_path))
        return 0
    plan_path = args.plan or default_plan(args.source)
    plan = load_plan(plan_path)
    text = args.source.read_text(encoding="utf-8-sig")
    errors = check_text(text, plan, final=getattr(args, "final", False), source_dir=args.source.parent)
    if errors:
        for line, message in errors:
            print("{}:{}: {}".format(args.source, line, message), file=sys.stderr)
        print("FAIL: {} issue(s).".format(len(errors)), file=sys.stderr)
        return 1
    if args.command == "check":
        print("PASS: " + str(args.source))
        return 0
    output = args.output or args.source.with_name("README.md")
    if output.resolve() in (args.source.resolve(), plan_path.resolve()):
        raise ValueError("Final output must differ from the draft and plan.")
    # Only validated editing markers are removed; TODOs can never be erased to pass.
    text = strip_markers(text)
    if plan["toc"] == "auto" and len(text.splitlines()) < 100:
        headings, _, _, _ = scan(text)
        toc_title = TEXT[plan["language"]]["toc"]
        toc = next((h for h in headings if h["level"] == 2 and h["title"] == toc_title), None)
        if toc:
            lines = text.splitlines(keepends=True)
            end = next((h["line"] - 1 for h in headings if h["level"] == 2 and h["line"] > toc["line"]), len(lines))
            text = "".join(lines[:toc["line"] - 1] + lines[end:])
    text = text.rstrip() + "\n"
    if check_text(text, plan, final=True, source_dir=output.parent):
        raise ValueError("Final output failed validation; no file was written.")
    write_file(output, text, args.force)
    print("FINALIZED: " + str(output))
    return 0


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        return run(args)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
