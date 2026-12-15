<h3 align="center">
  <img src="assets/aimi-character.png" width="120" alt="Aimi" /><br />
  Aimi · 艾米
</h3>

<p align="center">一个柔软的小助手，把项目说明整理清楚。</p>

<p align="center">
  <a href="skills/aidme/SKILL.md"><img src="https://img.shields.io/badge/AIDME-v0.0.1-f2b5bd?style=for-the-badge&amp;labelColor=493e50" alt="AIDME v0.0.1" /></a>
  <a href="#安装-aidme"><img src="https://img.shields.io/badge/Python-3.8%2B-d8c8eb?style=for-the-badge&amp;labelColor=493e50" alt="Python 3.8+" /></a>
  <a href="https://github.com/zzpong/Aimi/issues"><img src="https://img.shields.io/badge/Say-Hello-f4d6ba?style=for-the-badge&amp;labelColor=493e50" alt="问题与建议" /></a>
</p>

![Aimi · 艾米 · README 文档助手](assets/aimi-banner.png)

> <strong>Aimi（艾米）</strong>是你的项目文档小助手，帮你把代码和资料整理成清楚、好用的说明。

艾米抱着一本 README，用 **AIDME** 技能整理安装步骤、使用说明和流程图。头顶的小小书页折角，是它的标记。

## 🌸 预览

<details>
<summary>🩷 认识艾米</summary>

<p align="center"><img src="assets/aimi-character.png" width="360" alt="抱着 README、带有书页折角的毛绒吉祥物 Aimi" /></p>

</details>

<details open>
<summary>🎨 README 文档助手</summary>

![有艾米与没艾米的 README](assets/aimi-handdrawn.png)

</details>

## ✨ Showcase

同一项目的三份 README：章节框架与原文节选。

| 直接生成 | 纯文技能 | Aimi |
| :---: | :---: | :---: |
| ![直接生成的章节框架与原文节选](showcase/mc6860/assets/no-skill-overview.svg) | ![纯文技能（无脚本）的章节框架与原文节选](showcase/mc6860/assets/text-skill-overview.svg) | ![Aimi 的章节框架与原文节选](showcase/mc6860/assets/aimi-overview.svg) |
| [完整 README ↗](showcase/mc6860/no-skill.md) | [完整 README ↗](showcase/mc6860/text-skill.md) | [完整 README ↗](showcase/mc6860/aimi.md) |

## 🧸 使用

准备 Python 3.8 或更高版本，以及能读取项目文件、执行命令的 AI 编程助手。下面以 Codex 为例：

### 安装 AIDME

使用有仓库访问权限的 GitHub 账号克隆：

```sh
git clone --branch formal https://github.com/zzpong/Aimi.git
cd Aimi
```

将 `skills/aidme` 复制到个人技能目录 `~/.agents/skills/`。已有同名技能时，先备份现有版本。

<details>
<summary>Windows · PowerShell</summary>

```powershell
$skillsDir = Join-Path $env:USERPROFILE '.agents/skills'
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
if (Test-Path (Join-Path $skillsDir 'aidme')) { throw 'aidme 已存在，请先备份。' }
Copy-Item -LiteralPath './skills/aidme' -Destination $skillsDir -Recurse
```

</details>

<details>
<summary>macOS / Linux · Shell</summary>

```sh
mkdir -p "$HOME/.agents/skills"
if [ -e "$HOME/.agents/skills/aidme" ]; then
  echo 'aidme 已存在，请先备份。'
else
  cp -R skills/aidme "$HOME/.agents/skills/"
fi
```

</details>

安装后在 Codex 技能列表中找到 AIDME；若列表尚未更新，重启 Codex。详见 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)。

### 交给艾米

在目标项目的对话中输入：

```text
使用 $aidme 为当前项目生成 README。
```

告诉艾米当前版本的测试状态和 README 文档覆盖范围，它会读取项目、整理图文，并交付 `README.md`。

![AIDME 从项目资料到 README 的流程](assets/usage-flow.svg)

## 🙋 常见问题

**Aimi 和 AIDME 是什么关系？**

Aimi 是项目文档助手的名字，AIDME 是它用来生成和维护 README 的技能 `aidme`。

**已有 README 也能用吗？**

可以。告诉艾米要调整的部分，例如“使用 $aidme 更新安装步骤，保留其他内容”。

**想了解具体规则？**

查看 [技能说明](skills/aidme/SKILL.md) 和 [写作规范](skills/aidme/writing_style.md)。

## 💝 鸣谢

- [Standard Readme](https://github.com/RichardLitt/standard-readme)：文档结构参考。
- [poteto](https://github.com/poteto)：对比图的构图参考。
- [Catppuccin for Discord](https://github.com/catppuccin/discord)：本 README 的布局、配色与展示方式参考；页尾使用 [Catppuccin 原版小猫](https://github.com/catppuccin/catppuccin/blob/main/assets/footers/gray0_ctp_on_line.svg)，保留其 [MIT 许可](assets/catppuccin-LICENSE)。

&nbsp;

<p align="center"><img src="assets/catppuccin-footer.svg" alt="Catppuccin 原版线条小猫" /></p>
<p align="center">Copyright &copy; 2026-present <a href="https://github.com/zzpong">zzpong</a></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-b7bdf8?style=for-the-badge&amp;labelColor=363a4f" alt="License: MIT" /></a></p>
