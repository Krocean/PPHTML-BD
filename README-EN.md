# PPHTML-BD

[한국어](README.md) · **English** · [简体中文](README-ZH.md) · [日本語](README-JA.md)

<h2>Converting PPT to HTML always came out tacky,<br>so I just crammed the HTML into the PPT.</h2>

<h3>And made editing dead easy.</h3>

[![release](https://img.shields.io/github/v/release/Krocean/PPHTML-BD?label=release)](https://github.com/Krocean/PPHTML-BD/releases)
[![GitHub stars](https://img.shields.io/github/stars/Krocean/PPHTML-BD?style=flat)](https://github.com/Krocean/PPHTML-BD/stargazers)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757)](#3-claude-code-plugin)

![Starting the slide show from the PowerPoint editor: every slide becomes a live web page in place (real screen recording)](assets/demo.gif)

<sub>A real PowerPoint slide show recording. The decks shown are unofficial design homages with no relation to the companies named; all 18 are in [ppt-html-examples](https://github.com/Krocean/ppt-html-examples).</sub>

Modern web pages run live inside a PowerPoint slide show: scrolling, animation, glass effects, 3D, canvas/WebGL, forms, View Transitions. If a current browser can do it, the slide can do it.
Tell your coding agent (Claude Code, OpenAI Codex or Gemini CLI) "turn this into a deck people can click through" and you get a `.pptm`.

- 📦 **One file**: the same `.pptm` runs in PowerPoint for Windows and in PowerPoint for Mac. No server, nothing to install: just send the file.
- ⚡ **Fast**: one page takes about two seconds to build, ten pages about five (two or three times that on a slow PC). The next slide is prepared ahead, so Space simply moves on.
- ✏️ **Edit by asking**: "change the numbers on slide 3", "make it look like this site". During the show you can also fix text in place with the pencil tool.
- 🎨 **Ready-made pieces**: 23 example pages, 17 themes, 5 sequences (pitch, quarterly review, product launch, status report, meeting).
- 🧩 **One-line install**: in Claude Code, `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

If it is useful to you, a GitHub ⭐ helps other people find it.

**[▶ Live demo in your browser](https://krocean.github.io/ppt-html-examples/)** · [18 example decks](https://github.com/Krocean/ppt-html-examples) · [100 example decks by genre](https://github.com/Krocean/ppt-html-100-decks) · [Install](#install) · [Changelog](CHANGELOG.md) · [How it works](references/how-it-works.md) · [Share your results](https://github.com/Krocean/PPHTML-BD/discussions)

![Starting the slide show on a plain slide: the slide burns away and a rocket lifts off in place (real screen recording)](assets/spacex.gif)

<sub>Start the slide show on a plain slide: it burns away and a rocket lifts off right there. A real PowerPoint slide show recording. An unofficial design homage with no relation to SpaceX; get the deck from [ppt-html-examples](https://github.com/Krocean/ppt-html-examples).</sub>

> Most of the docs (`SKILL.md`, `references/`) are in Korean for now. Your agent reads them either way; translations are welcome.

> **Sister project: [XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** runs live HTML pages on Excel sheets, linked both ways with the cells.
>
> **100 example decks by genre: [ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** holds one deck for each of 100 presentation genres (business plan, quarterly review, portfolio, thesis defence, school lesson, community meeting, ...). [Browse them in a browser](https://krocean.github.io/ppt-html-100-decks/), download one, or tell your AI tool "build my deck following the closest example in this repository". The decks are in Korean.

## How is this different?

| | HTML slides | Native-shape PPTX | **ppt-html** |
|---|---|---|---|
| What you get | `.html` | `.pptx` | one `.pptm` (and a web version `.html` if you want one) |
| Where you present | browser | PowerPoint | PowerPoint slide show (Windows and Mac) |
| Scrolling, inputs, canvas, WebGL | yes | PowerPoint animations and transitions only | yes, inside the slide show |
| Drop into an existing PPT deck | opens separately | yes | yes, on any slide, in any area |
| Edit as shapes in PowerPoint | no | yes | HTML slides are changed by asking the agent, or with the pencil during the show; the same page can also be converted to a `.pptx` of shapes |

It fits when people ask you for "a PowerPoint file" but you want the screen to behave like the web.

## Install

Pick one.

**1. Ask your agent (easiest)**: open Claude Code, Codex or Gemini CLI and say

```text
Install this skill: https://github.com/Krocean/PPHTML-BD
```

**2. git**: Claude Code reads the folder `.claude`, Codex and Gemini CLI read `.agents`. For a new version, run `git pull` in that folder.

```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.claude/skills/ppt-html"
```
```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.agents/skills/ppt-html"
```

### 3. Claude Code plugin

One line in Claude Code 2.1.275 or later. New versions arrive through the plugin menu (`/plugin`).

```text
/plugin install ppt-html --marketplace Krocean/PPHTML-BD
```

Older versions take two lines, one after the other. If you already cloned the folder of method 2, delete it (the skill would show up twice).

```text
/plugin marketplace add Krocean/PPHTML-BD
/plugin install ppt-html@ppt-html
```

**4. The skills command** (Node.js 22.20 or later): `npx skills add Krocean/PPHTML-BD -g`

Restart your agent and ask:

- "Turn this into slides people can click through inside PowerPoint" (paste your text, numbers and tables below it)
- "Put my content on slides in the style of this site (or this PPT)"
- "Make a PPT from this HTML", "put this table on the right of slide 3 of this deck"
- "Turn this PPT into a web page that opens anywhere", "turn this HTML into shapes I can edit"

**What you need**: to build, Chrome or Edge and Python 3.9 or later (on a Windows PC without one it is fetched by itself: 15 MB, no administrator). PowerPoint is needed only for showing. It does not work in the web chats of claude.ai, ChatGPT or Gemini.

Once, on first use, the agent asks whether it may star this repository. If you say no, everything works the same and it never asks again; it never stars without your yes ([star.py](scripts/star.py)).

## Without an agent

There is one command: `scripts\pptm.cmd` on Windows, `python3 scripts/pptm.py` on a Mac or Linux. On Windows you can also drop HTML files on `pptm.cmd`.

| To | Command |
|---|---|
| make a deck from HTML | `pptm.cmd first.html second.html -o talk.pptm` (or give a folder) |
| start a new deck | `pptm.cmd new talk "Why now" "What we do" "Numbers"`, write the pages, `pptm.cmd talk` |
| add to an existing PPT | `pptm.cmd deck.pptx first.html` |
| look and measure | `pptm.cmd talk --check --pictures shots` · `pptm.cmd talk --smooth` |
| read a design | `pptm.cmd style https://example.com --name brand` |
| web version · editable shapes | add `--web` · `--shapes` |
| turn an older deck into the new single file | `pptm.cmd old.pptm` |
| check this computer | `pptm.cmd --doctor` |

Everything else is in [SKILL.md](SKILL.md) and [references](references) (Korean; your agent reads them either way).

## What it does

[![The 23 example pages: cover, agenda, big number, KPI, pricing, timeline, comparison, poll and more](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>The 23 bundled example pages (sample text is Korean). Every one of them is clickable and animated inside the slide show.</sub>

- **Pages go in as they are.** React and Vue builds work too, and a file that holds a whole deck (reveal.js, Marp, one of your own) becomes one slide per slide. Fonts, pictures and CDN libraries are put into the file when it is built, so the venue needs no internet.
- **Space just works.** It scrolls down a long page and goes on to the next slide at its end, also after you have clicked into the page.
- **Follows a design.** Reads colours, fonts and shapes from a web address, HTML, PPT or picture into a theme and a `design.md`.
- **Presenter tools.** Move the mouse to the bottom right corner: a pencil for the text, a pen, zoom, and a slide picker. On Windows, edits and poll results stay in the file.
- **Measures smoothness.** `--smooth` counts the pictures per second of every slide at 4K and says why one is slow.
- **Editable shapes.** The same page as boxes, text boxes and tables in a `.pptx`, or single elements on a slide of a deck you already have ([shapes.md](references/shapes.md)).

[![The same KPI page in all 17 themes](assets/kit/themes.png)](assets/kit/themes.png)

<sub>One page in all 17 themes. "Switch the theme to ink" is all it takes.</sub>

## Opening a built file

Pages move in the **slide show (F5)**. The editor shows a picture.

- **Windows**: the first time, press **[Enable Content]** on the yellow bar. For a file that came by mail or messenger, tick **[Unblock]** in its Properties first.
- **Mac** (Microsoft 365): PowerPoint asks once about macros. Either answer works.
- **Anywhere else** (phones, the web, a work PC that blocks macros) the same place shows a picture. Send the `.html` made with `--web` along.

| Situation | Try this |
|---|---|
| Only pictures on Windows | Are you in the slide show, and did you press [Enable Content]? If so, look at the `NO` lines of `pptm.cmd --doctor` |
| Only pictures on a Mac | Update PowerPoint. If an older version made the file, run `python3 scripts/pptm.py deck.pptm` once |
| "cannot start because it isn't set up properly" | An older version made the file. Run `pptm.cmd deck.pptm` once |
| The agent doesn't know the skill | Is there a `.claude/skills/ppt-html/SKILL.md` (Codex and Gemini: `.agents/…`)? Then restart the agent |
| Still stuck | Open an [issue](https://github.com/Krocean/PPHTML-BD/issues) with the output of `--doctor`, without user names and paths |

## How it works

The file holds the pages and two ways to run them. On Windows a small macro puts **Microsoft Edge's engine (WebView2)** into the slide show window, exactly over the HTML area. On a Mac, PowerPoint itself runs the same page as Microsoft 365 **interactive content**. Where neither works there is a picture. More: [how-it-works.md](references/how-it-works.md) (Korean).

**It contains a macro. Can I trust it?** Its source is in [dev/vba](dev/vba) as plain text, and `python3 dev/vba.py check` shows that the one in the files is the same. It does not change the registry, security settings or trusted locations, and it does not remove the block mark from files. You need not enable it (you will see pictures). Found a security problem? See [SECURITY.md](SECURITY.md).

## Where it stands (honestly)

- **Mac**: checked in the real PowerPoint for Mac 16.115 with real key and mouse input (macOS 15 and 26 at GitHub, Apple silicon and Intel, not signed in): turning pages (a deck of a hundred slides too), clicking, dragging, typing, scrolling, fonts, 60 pictures a second, Presenter View on two screens, a Retina screen. Sound, video and links to the internet do nothing in a show on a Mac: PowerPoint for Mac blocks them.
- **Windows**: files of this version (4.0) have not been opened in the real PowerPoint for Windows yet. The macro inside is byte for byte that of 3.x, whose decks were checked in PowerPoint on Windows 11 (16.0.20625).
- Not checked: Korean, Japanese or Chinese input methods, touch, a signed-in Mac, the speed on a Mac that is not a virtual one. The full list: [mac-powerpoint.md](references/mac-powerpoint.md) (Korean).

The biggest help is telling us how it went for you, working or not, in an issue. A short description for AI agents is in [llms.txt](llms.txt).

## Contributing

Anyone can read the code and propose changes (pull requests). A maintainer reviews and accepts each one.
Please read [CONTRIBUTING.md](CONTRIBUTING.md) first, and the [code of conduct](CODE_OF_CONDUCT.md).

Made a deck with this skill? Show it in [Discussions](https://github.com/Krocean/PPHTML-BD/discussions). With your permission it can go into the examples.

## Featured in

- [awesome-codex-ppt-skills](https://github.com/zhuyansen/awesome-codex-ppt-skills): a curated list of PPT skills
- [agents.nix](https://github.com/sudosubin/agents.nix): agent skills packaged for Nix

## License

[MIT](LICENSE). Bundled fonts and build tools follow their own open licenses: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

## Star History

<a href="https://star-history.com/#Krocean/PPHTML-BD&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Krocean/PPHTML-BD&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=Krocean/PPHTML-BD&type=Date" />
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=Krocean/PPHTML-BD&type=Date" />
  </picture>
</a>
