# PPHTML-BD

[한국어](README.md) · [English](README-EN.md) · **简体中文** · [日本語](README-JA.md)

<h2>把 PPT 转成 HTML，怎么看都土，<br>干脆把 HTML 直接塞进了 PPT。</h2>

<h3>改起来特别简单。</h3>

[![release](https://img.shields.io/github/v/release/Krocean/PPHTML-BD?label=release)](https://github.com/Krocean/PPHTML-BD/releases)
[![GitHub stars](https://img.shields.io/github/stars/Krocean/PPHTML-BD?style=flat)](https://github.com/Krocean/PPHTML-BD/stargazers)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757)](#安装)

![在 PowerPoint 编辑界面开始放映后，每一页幻灯片都变成原地运行的网页（真实录屏）](assets/demo.gif)

<sub>这是真实的 PowerPoint 幻灯片放映录屏。画面中的演示文稿是非官方的设计致敬示例，与相关公司无关；全部 18 套在 [ppt-html-examples](https://github.com/Krocean/ppt-html-examples)。</sub>

现代网页直接在 PowerPoint 幻灯片放映里运行：滚动、动画、毛玻璃、3D、Canvas/WebGL、输入框，浏览器能做的，幻灯片上都能做。
对你的 AI（Claude Code、OpenAI Codex、Gemini CLI）说一句“把这些内容做成可以点的演示文稿”，就能拿到一个 `.pptm`。

- ✏️ **用说的来改**：“把第 3 页的数字改一下”“换成这个网站的风格”，AI 帮你改。放映时也可以用铅笔工具直接改字。
- 🎨 **现成素材**：23 个示例页面、17 套主题、5 套流程（融资路演、季度汇报、产品发布、工作汇报、会议）。
- 📦 **只有一个文件**：不需要服务器，不需要加载项，就一个 `.pptm`。宏被禁用的环境，还会同时生成网页版 `.html`。
- 🧩 **一行安装**：在 Claude Code 里输入 `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

如果对你有用，请点一个 GitHub ⭐，能帮更多人找到它。

**[▶ 在浏览器里直接看效果](https://krocean.github.io/ppt-html-examples/)** · [18 套示例](https://github.com/Krocean/ppt-html-examples) · [按类型分的 100 套示例](https://github.com/Krocean/ppt-html-100-decks) · [安装](#安装) · [更新记录](CHANGELOG.md) · [交流反馈](https://github.com/Krocean/PPHTML-BD/discussions)

> **一次制作，得到 Windows 用和 Mac 用两个文件。** 不管在 Windows 还是 Mac 上制作，都会同时生成 Windows 用的 `deck.pptm`（宏 + Edge）和 Mac 用的 `deck_Mac.pptm`（Microsoft 365 交互内容），两个文件显示同样的画面。3.6 及以前是放在一个文件里的，但没有交互内容功能的 Windows PowerPoint 会把它当成未安装的加载项并在页面上显示错误，所以从 3.7 起分成两个文件。在 Mac 上打开 `_Mac.pptm` 时会问一次是否启用宏，选哪个 HTML 页都能运行（不确定就选 **Disable Macros**）。点进 HTML 页之后，先按一次 **Esc** 再用方向键翻页。

![在普通幻灯片上开始放映，幻灯片烧掉，火箭原地发射（真实录屏）](assets/spacex.gif)

<sub>真实的 PowerPoint 放映录屏。非官方的设计致敬示例，与 SpaceX 无关。</sub>

> 详细文档（`SKILL.md`、`references/`）目前以韩文为主，AI 读起来没有问题。完整说明请看 [English README](README-EN.md)，欢迎帮忙翻译。

> **姊妹项目：[XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** 让 HTML 页面直接在 Excel 工作表上运行，并与单元格双向联动。
>
> **按类型分的 100 套示例：[ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** 为 100 种演示类型（商业计划书、季度汇报、作品集、论文答辩、课堂教学、聚会主持等）各做了一套演示文稿。可以[在浏览器里浏览](https://krocean.github.io/ppt-html-100-decks/)、下载使用，或者对 AI 工具说“参考这个仓库里最接近的示例来做我的演示文稿”。示例内容为韩文。

## 和其他做法有什么不同

用 AI 做演示文稿大致有两条路：做成在浏览器里打开的 HTML 幻灯片，或者生成由原生形状组成的 PPTX。ppt-html 在两者之间：文件是 PowerPoint，画面是网页。

| | HTML 幻灯片 | 原生形状 PPTX | **ppt-html** |
|---|---|---|---|
| 得到的文件 | `.html` | `.pptx` | 一个 `.pptm`（外加网页版 `.html`） |
| 在哪里演示 | 浏览器 | PowerPoint | PowerPoint 幻灯片放映 |
| 滚动、输入框、Canvas、WebGL | 可以 | 仅限 PowerPoint 自带的动画和切换 | 可以（就在放映里） |
| 插进已有的 PPT | 需要另外打开 | 可以 | 可以（任意一页、任意位置） |
| 在 PowerPoint 里当形状直接改 | 不行 | 可以 | HTML 页不行（让 AI 改，放映时用铅笔改） |

适合这种情况：对方要的是“PPT 文件”，但你希望画面像网页一样能动。如果必须一个形状一个形状手工修改，原生形状的方案更合适。

## 里面有什么

[![23 个示例页面：封面、目录、大数字、KPI、价格表、时间线、对比、投票等](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>自带的 23 个示例页面（示例文字为韩文），点击看大图。每一页在放映中都能点、能动。</sub>

[![同一个 KPI 页面套上 17 套主题](assets/kit/themes.png)](assets/kit/themes.png)

<sub>同一页套上 17 套主题。说一句“主题换成 ink”就行。</sub>

- **用自己的内容做可交互的 PPT**：把文字、数字、表格做成网页，在放映中原地运行。字体打包进文件，换一台电脑样子也不变。
- **照着参考做设计**：给一个网址、HTML、PPT 或图片，读出颜色、字体和形状，生成主题和 `design.md`。
- **把现成的 HTML 放上去**：写好的 HTML 原样放到幻灯片上，React / Vue 的构建结果也可以。可以插到已有 PPT 的指定位置，原文件不会被改动。
- **把 PPT 转成网页**：`.pptx` 转成一个到处都能打开的 `.html`。
- **演示工具**：页码缩略图跳转、铅笔改字、画笔、点击放大；投票等选择结果保存在文件里。
- **把 HTML 变成可编辑的形状**（3.5）：把同一个 HTML 页面重新画成矩形、文本框、图片、线条和表格，生成 `.pptx`（`html2shapes.ps1`，不含宏）。也可以只把元素放进已有演示文稿的指定幻灯片和位置。放映中页面可以自己添加形状（`pptHtml.addShapes`），放在 HTML 上方的 PowerPoint 形状在放映时也能看到。
- **自动检查**：做完后在看不见的 PowerPoint 里跑一遍真正的放映，逐页确认没有错误。

## 安装

任选一种即可。

**1. 让 AI 来装（最简单）**

```text
帮我安装这个 skill：https://github.com/Krocean/PPHTML-BD
```

**2. Claude Code 插件**（Claude Code 2.1.275 及以上）

```text
/plugin install ppt-html --marketplace Krocean/PPHTML-BD
```

**3. skills 命令**（Node.js 22.20 及以上）

```powershell
npx skills add Krocean/PPHTML-BD -g
```

**4. git clone**

Claude Code：

```powershell
git clone https://github.com/Krocean/PPHTML-BD.git "$env:USERPROFILE\.claude\skills\ppt-html"
```

Codex · Gemini CLI：

```powershell
git clone https://github.com/Krocean/PPHTML-BD.git "$env:USERPROFILE\.agents\skills\ppt-html"
```

Mac（上面两行是 PowerShell 用的，在终端里用下面的。第一行是 Claude Code，第二行是 Codex · Gemini CLI）：

```sh
git clone https://github.com/Krocean/PPHTML-BD.git ~/.claude/skills/ppt-html
git clone https://github.com/Krocean/PPHTML-BD.git ~/.agents/skills/ppt-html
```

装好后重启 AI，说一句“用 ppt-html skill 检查一下这台电脑能不能用”，会列出 OK / NOTE / PROBLEM。

### 第一次使用时会问一次 Star

第一次让它制作东西时，AI 会在开始之前**问一次**：可不可以给这个仓库点 Star（★）。在 Windows 上做还是在 Mac 上做，做 PPT、放现成的 HTML 还是转换，都一样。

- 回答“可以”：如果已经用 [GitHub CLI](https://cli.github.com/)（`gh`）登录，就用那个账号直接点；否则在浏览器里打开仓库页面，由你自己点。
- 回答“不用”：直接跳过，以后不再问。**功能完全一样。**
- 回答只连同日期保存在这台电脑上（不会发到任何地方）：Windows 是 `%LOCALAPPDATA%\ppt-html\star.json`，Mac 是 `~/Library/Application Support/ppt-html/star.json`。删掉这个文件就会再问一次。
- 没有你的同意绝不会点。它做的事都写在 [scripts/star.ps1](scripts/star.ps1)（Windows）和 [scripts/star.py](scripts/star.py)（Mac 等）里。

## 需要什么

- **在 Windows 上制作**：Windows 10 / 11 和 PowerPoint 桌面版（Microsoft 365 或 Office 2013 及以上）。想同时得到 Mac 用的文件，再装一个 **Python 3.9+**。
- **在 Mac 上制作**：Python 3.9+（系统自带的 `/usr/bin/python3` 也可以）：`python3 scripts/portable_pptm.py -o deck.pptm first.html second.html`
- Claude Code、OpenAI Codex、Gemini CLI 之一。claude.ai、ChatGPT、Gemini 的网页聊天里不能用。
- 需要 Microsoft PowerPoint，WPS 上没有验证过。

## 原理

- 放映开始时，文件里的一小段宏把 **Microsoft Edge 的引擎（WebView2）** 放进放映窗口，正好盖在 HTML 区域上。页面就存在文件里。
- 没有 WebView2 的电脑会退回 IE11 引擎和自动转换的副本，再不行就显示同一位置的静态图片，文件不会坏。
- Mac 用的文件（`deck_Mac.pptm`）在同一个位置以 Microsoft 365 **交互内容**的形式保存页面。PowerPoint for Mac 和禁用宏的新版 Microsoft 365 Windows PowerPoint 不用宏也能运行。Windows 用的文件里没有任何加载项。

### 里面有宏，可以放心吗

- 宏的源码以纯文本放在 [scripts/vba](scripts/vba)，每个文件里的代码都一样。
- 不改注册表、安全设置和受信任位置，也不会替你解除收到文件上的锁定标记。
- 不想启用宏也可以：Microsoft 365 PowerPoint 里 HTML 页以交互内容运行，一起生成的网页版 `.html` 用浏览器就能打开。
- 发现安全问题请看 [SECURITY.md](SECURITY.md)。

## 现在的状态（实话实说）

目前只在开发用的一台 Windows 11 电脑和 GitHub 的 macOS 运行器上的 PowerPoint for Mac 16.115.1 验证过，其他电脑和 Office 版本还没有确认。验证范围和限制写在 [English README](README-EN.md#where-it-stands-honestly)。在你的电脑上跑的结果（不管成不成）发到 [Issues](https://github.com/Krocean/PPHTML-BD/issues) 就是最大的帮助。

## 许可

[MIT](LICENSE)。随附的字体和构建工具遵循各自的开源许可：[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
