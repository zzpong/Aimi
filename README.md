<h3 align="center">
  <img src="assets/aimi-character.png" width="120" alt="Aimi" /><br />
  Aimi · 艾米宇宙
</h3>

<p align="center">同一个艾米，不同的职业与拿手好戏。</p>

<p align="center">
  <a href="skills/aidme/SKILL.md"><img src="https://img.shields.io/badge/AIDME-v0.0.1-f2b5bd?style=for-the-badge&amp;labelColor=493e50" alt="AIDME v0.0.1" /></a>
  <a href="#安装-aidme"><img src="https://img.shields.io/badge/Python-3.8%2B-d8c8eb?style=for-the-badge&amp;labelColor=493e50" alt="Python 3.8+" /></a>
  <a href="https://github.com/zzpong/Aimi/issues"><img src="https://img.shields.io/badge/Say-Hello-f4d6ba?style=for-the-badge&amp;labelColor=493e50" alt="问题与建议" /></a>
</p>

![Aimi · 艾米宇宙 · README 急救站](assets/aimi-banner.png)

> <strong>Aimi（艾米）</strong>是「艾米宇宙」的主角，以不同职业的装扮登场，每种形态都有自己的拿手技能。

现在登场的是**小护士艾米**，怀里抱着一本贴有创可贴的 README，用 **AIDME** 技能整理安装步骤、使用说明和流程图。

## 🌸 预览

<details>
<summary>🩷 认识艾米</summary>

<p align="center"><img src="assets/aimi-character.png" width="360" alt="抱着 README 的小护士 Aimi" /></p>

</details>

<details open>
<summary>🎨 README 急救站</summary>

![有艾米与没艾米的 README](assets/aimi-handdrawn.png)

</details>

## ✨ Showcase

同一个 MC6860 图文检索 SDK，三种生成方式。对比文字表达与章节组织，完整内容见 [showcase/](showcase/mc6860/)。

**直接生成** · 不使用 Skill，由 Codex 自由组织内容。

<details>
<summary>展开预览 · 直接生成</summary>

[查看完整 README](showcase/mc6860/no-skill.md)

![直接生成：README 开头与章节预览](showcase/mc6860/assets/no-skill-preview.png)

</details>

**文字规范** · 使用描述型 Skill，按文字规则编写。

<details>
<summary>展开预览 · 文字规范</summary>

[查看完整 README](showcase/mc6860/text-skill.md)

![文字规范：README 开头与章节预览](showcase/mc6860/assets/text-skill-preview.png)

</details>

**Aimi** · 使用脚本骨架组织章节，结合写作规范完成表达。

<details>
<summary>展开预览 · Aimi</summary>

[查看完整 README](showcase/mc6860/aimi.md)

![Aimi：README 开头与章节预览](showcase/mc6860/assets/aimi-preview.png)

</details>

## 🧸 使用

准备 Python 3.8 或更高版本，以及能读取项目文件、执行命令的 AI 编程助手。下面以 Codex 为例：

### 安装 AIDME

使用有仓库访问权限的 GitHub 账号克隆：

```sh
git clone https://github.com/zzpong/Aimi.git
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

告诉她当前版本的测试状态和 README 文档覆盖范围，她会读取项目、整理图文，并交付 `README.md`。

![AIDME 从项目资料到 README 的流程](assets/usage-flow.svg)

## 🙋 常见问题

**Aimi 和 AIDME 是什么关系？**

Aimi 是拥有不同职业形态的同一个角色，AIDME 是她以小护士形态使用的 README 急救技能 `aidme`。

**已有 README 也能用吗？**

可以。告诉她要调整的部分，例如“使用 $aidme 更新安装步骤，保留其他内容”。

**想了解具体规则？**

查看 [技能说明](skills/aidme/SKILL.md) 和 [写作规范](skills/aidme/writing_style.md)。

## 💝 鸣谢

- [Standard Readme](https://github.com/RichardLitt/standard-readme)：文档结构参考。
- [poteto](https://github.com/poteto)：手绘对比图的构图与表情参考。
- [Catppuccin for Discord](https://github.com/catppuccin/discord)：本 README 的布局、配色与展示方式参考；[页尾小猫改编](https://github.com/catppuccin/catppuccin/blob/main/assets/footers/gray0_ctp_on_line.svg)，保留其 [MIT 许可](assets/catppuccin-LICENSE)。

&nbsp;

<p align="center"><img src="assets/aimi-footer.svg" alt="戴着 Aimi 爱心护士帽的线条小猫" /></p>
<p align="center">Copyright &copy; 2026-present <a href="https://github.com/zzpong">zzpong</a></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-b7bdf8?style=for-the-badge&amp;labelColor=363a4f" alt="License: MIT" /></a></p>
