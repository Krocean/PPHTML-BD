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

- 📦 **只有一个文件**：同一个 `.pptm` 在 Windows 和 Mac 的 PowerPoint 里都能运行。不需要服务器，对方也不用安装任何东西，把文件发过去就行。
- ⚡ **快**：一页大约两秒，十页大约五秒就能做好（较慢的电脑要两三倍）。下一页会提前准备好，按空格键马上翻页。
- ✏️ **用说的来改**：“把第 3 页的数字改一下”“换成这个网站的风格”，AI 帮你改。放映时也可以用铅笔工具直接改字。
- 🎨 **现成素材**：23 个示例页面、17 套主题、5 套流程（融资路演、季度汇报、产品发布、工作汇报、会议）。
- 🧩 **一行安装**：在 Claude Code 里输入 `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

如果对你有用，请点一个 GitHub ⭐，能帮更多人找到它。

**[▶ 在浏览器里直接看效果](https://krocean.github.io/ppt-html-examples/)** · [18 套示例](https://github.com/Krocean/ppt-html-examples) · [按类型分的 100 套示例](https://github.com/Krocean/ppt-html-100-decks) · [安装](#安装) · [更新记录](CHANGELOG.md) · [交流反馈](https://github.com/Krocean/PPHTML-BD/discussions)

![在普通幻灯片上开始放映，幻灯片烧掉，火箭原地发射（真实录屏）](assets/spacex.gif)

<sub>真实的 PowerPoint 放映录屏。非官方的设计致敬示例，与 SpaceX 无关。</sub>

> 详细文档（`SKILL.md`、`references/`）目前以韩文为主，AI 读起来没有问题。完整说明请看 [English README](README-EN.md)，欢迎帮忙翻译。

> **姊妹项目：[XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** 让 HTML 页面直接在 Excel 工作表上运行，并与单元格双向联动。
>
> **按类型分的 100 套示例：[ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** 为 100 种演示类型（商业计划书、季度汇报、作品集、论文答辩、课堂教学、聚会主持等）各做了一套演示文稿。可以[在浏览器里浏览](https://krocean.github.io/ppt-html-100-decks/)、下载使用，或者对 AI 工具说“参考这个仓库里最接近的示例来做我的演示文稿”。示例内容为韩文。

## 和其他做法有什么不同

| | HTML 幻灯片 | 原生形状 PPTX | **ppt-html** |
|---|---|---|---|
| 得到的文件 | `.html` | `.pptx` | 一个 `.pptm`（需要的话再加网页版 `.html`） |
| 在哪里演示 | 浏览器 | PowerPoint | PowerPoint 幻灯片放映（Windows、Mac） |
| 滚动、输入框、Canvas、WebGL | 可以 | 仅限 PowerPoint 自带的动画和切换 | 可以（就在放映里） |
| 插进已有的 PPT | 需要另外打开 | 可以 | 可以（任意一页、任意位置） |
| 在 PowerPoint 里当形状直接改 | 不行 | 可以 | HTML 页让 AI 改，放映时用铅笔改；也可以把同一页做成形状组成的 `.pptx` |

适合这种情况：对方要的是“PPT 文件”，但你希望画面像网页一样能动。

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

**3. skills 命令**（Node.js 22.20 及以上）：`npx skills add Krocean/PPHTML-BD -g`

**4. git**：Claude Code 用 `.claude` 文件夹，Codex 和 Gemini CLI 用 `.agents` 文件夹。以后在该文件夹里运行 `git pull` 就能更新。

```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.claude/skills/ppt-html"
```
```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.agents/skills/ppt-html"
```

装好后重启 AI，说一句“把这些内容做成可以在 PPT 里点的页面”，再把文字、数字、表格贴在下面。

**需要什么**：制作时需要 Chrome 或 Edge，以及 Python 3.9 及以上（Windows 上没有的话会自动下载，15 MB，不需要管理员权限）。只有观看时才需要 PowerPoint（WPS 没有验证过）。claude.ai、ChatGPT、Gemini 的网页聊天里不能用。

第一次使用时，AI 会问一次可不可以给这个仓库点 Star。不同意也没关系，功能完全一样，以后不再问；没有你的同意绝不会点（[star.py](scripts/star.py)）。

## 自己动手用

命令只有一个：Windows 用 `scripts\pptm.cmd`，Mac 和 Linux 用 `python3 scripts/pptm.py`。在 Windows 上也可以把 HTML 文件直接拖到 `pptm.cmd` 上。

| 想做什么 | 命令 |
|---|---|
| 把 HTML 做成 PPT | `pptm.cmd first.html second.html -o talk.pptm`（也可以给一个文件夹） |
| 新建一套演示文稿 | `pptm.cmd new talk "背景" "方案" "数字"` → 写页面 → `pptm.cmd talk` |
| 放进已有的 PPT | `pptm.cmd deck.pptx first.html` |
| 查看、测量 | `pptm.cmd talk --check --pictures shots` · `pptm.cmd talk --smooth` |
| 读取设计 | `pptm.cmd style https://example.com --name brand` |
| 网页版、可编辑形状 | 加上 `--web` · `--shapes` |
| 把旧文件变成新的单一文件 | `pptm.cmd old.pptm` |
| 检查这台电脑 | `pptm.cmd --doctor` |

## 能做什么

[![23 个示例页面：封面、目录、大数字、KPI、价格表、时间线、对比、投票等](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>自带的 23 个示例页面（示例文字为韩文）。每一页在放映中都能点、能动。</sub>

- **写成什么样就放成什么样。** React、Vue 的构建结果也可以；一个文件里装着整套幻灯片的 HTML（reveal.js、Marp 等）会按页拆成一张张幻灯片。字体、图片、CDN 库在制作时就放进文件，会场没有网络也能运行。
- **空格键自然翻页。** 长页面先往下滚，到底了就翻到下一页。点进页面之后也一样。
- **照着参考做设计**：从网址、HTML、PPT 或图片读出颜色、字体和形状，生成主题和 `design.md`。
- **演示工具**：把鼠标移到右下角，就会出现改字的铅笔、画笔、放大和页面列表。在 Windows 上，改过的内容和投票结果会留在文件里。
- **测量流畅度**：`--smooth` 在 4K 下测出每一页每秒画多少次，慢的话告诉你原因。
- **变成可编辑的形状**：把同一页做成矩形、文本框和表格组成的 `.pptx`，也可以只把元素放进已有的幻灯片。

[![同一个 KPI 页面套上 17 套主题](assets/kit/themes.png)](assets/kit/themes.png)

<sub>同一页套上 17 套主题。说一句“主题换成 ink”就行。</sub>

## 打开做好的文件

在**幻灯片放映（F5）**里运行，编辑界面里是静态图片。

- **Windows**：第一次打开时点黄色栏上的 **[启用内容]**。通过邮件或聊天软件收到的文件，先在文件属性里勾选 **[解除锁定]**。
- **Mac**（Microsoft 365）：会问一次宏，选哪个都能运行。
- **其他地方**（手机、网页版、禁用宏的公司电脑）会在同一位置显示图片，请把用 `--web` 做的 `.html` 一起发过去。
- 旧版本做的文件在 Mac 上只显示图片，或者在 Windows 上提示“未正确安装，无法启动此功能”时，运行一次 `pptm.cmd 那个文件.pptm` 即可。

## 原理

文件里有页面，还有运行它的两条路。在 Windows 上，一小段宏把 **Microsoft Edge 的引擎（WebView2）** 放进放映窗口，正好盖在 HTML 区域上。在 Mac 上，PowerPoint 自己把同一个页面当作 Microsoft 365 **交互内容**来运行。两条路都走不通的地方显示图片。

**里面有宏，可以放心吗？** 源码以纯文本放在 [dev/vba](dev/vba)，用 `python3 dev/vba.py check` 可以确认文件里的宏和它一样。不改注册表、安全设置和受信任位置，也不会替你解除文件的锁定标记。发现安全问题请看 [SECURITY.md](SECURITY.md)。

## 现在的状态（实话实说）

- **Mac**：在真正的 PowerPoint for Mac 16.115 上用真实的按键和鼠标输入验证过（GitHub 的 macOS 15 和 26，Apple 芯片和 Intel，未登录）。在 Mac 上放映时，声音、视频和互联网链接不起作用：PowerPoint for Mac 会拦截它们。
- **Windows**：这一版（4.0）的文件还没有在真正的 Windows 版 PowerPoint 里打开过。里面的宏和 3.x 逐字节相同，3.x 的文件在 Windows 11 的 PowerPoint 上验证过。

在你的电脑上跑的结果（不管成不成）发到 [Issues](https://github.com/Krocean/PPHTML-BD/issues) 就是最大的帮助。

## 许可

[MIT](LICENSE)。随附的字体和构建工具遵循各自的开源许可：[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
