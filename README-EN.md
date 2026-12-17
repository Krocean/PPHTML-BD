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

- ✏️ **Edit by asking**: "change the numbers on slide 3", "make it look like this site". During the show you can also fix text in place with the pencil tool.
- 🎨 **Ready-made pieces**: 23 example pages, 17 themes, 5 sequences (pitch, quarterly review, product launch, status report, meeting).
- 📦 **Just send the file**: no server, no add-in, only a `.pptm`. A web version `.html` is built alongside it for places where macros are blocked.
- 🧩 **One-line install**: in Claude Code, `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

If it is useful to you, a GitHub ⭐ helps other people find it.

**[▶ Live demo in your browser](https://krocean.github.io/ppt-html-examples/)** · [한국어](README.md) · [18 example decks](https://github.com/Krocean/ppt-html-examples) · [100 example decks by genre](https://github.com/Krocean/ppt-html-100-decks) · [Install](#install) · [Changelog](CHANGELOG.md) · [How it works](references/how-it-works.md) · [Share your results](https://github.com/Krocean/PPHTML-BD/discussions)

> **A file for Windows and one for the Mac, from one build.** Whether a deck is built on Windows or on a Mac, you get `deck.pptm` for Windows (a macro that hosts Edge) and `deck_Mac.pptm` for PowerPoint for Mac (the same pages as Microsoft 365 interactive content), and both show the same screens. Up to 3.6 both were in one file. A PowerPoint for Windows without interactive content takes it for an add-in that is not installed and puts an error over the page, so 3.7 splits them. On a Mac, opening the `_Mac.pptm` asks once about macros: either answer works (when unsure, **Disable Macros**). After clicking into an HTML slide, press **Esc** once, then the arrow keys. The web version `.html` also opens on phones. **[Workshop example for the Mac](examples/mac/Workshop-Mac.pptm)** · [Windows and Mac: compatibility and verification](references/mac-powerpoint.md)

![Starting the slide show on a plain slide: the slide burns away and a rocket lifts off in place (real screen recording)](assets/spacex.gif)

<sub>Start the slide show on a plain slide: it burns away and a rocket lifts off right there. A real PowerPoint slide show recording. An unofficial design homage with no relation to SpaceX; get the deck from [ppt-html-examples](https://github.com/Krocean/ppt-html-examples).</sub>

> Most of the docs (`SKILL.md`, `references/`) are in Korean for now. Your agent reads them either way; translations are welcome.

> **Sister project: [XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** runs live HTML pages on Excel sheets, linked both ways with the cells.
>
> **100 example decks by genre: [ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** holds one deck for each of 100 presentation genres (business plan, quarterly review, portfolio, thesis defence, school lesson, community meeting, ...). [Browse them in a browser](https://krocean.github.io/ppt-html-100-decks/), download one, or tell your AI tool "build my deck following the closest example in this repository". The decks are in Korean.

## How is this different?

There are two usual ways to make a deck with AI: HTML slides you open in a browser, or a PPTX built from native shapes. ppt-html sits between them. The file is PowerPoint; the screen is a web page.

| | HTML slides | Native-shape PPTX | **ppt-html** |
|---|---|---|---|
| What you get | `.html` | `.pptx` | one `.pptm` (+ a web version `.html`) |
| Where you present | browser | PowerPoint | PowerPoint slide show |
| Scrolling, inputs, canvas, WebGL | yes | PowerPoint animations and transitions only | yes, inside the slide show |
| Drop into an existing PPT deck | opens separately | yes | yes, on any slide, in any area |
| Edit as shapes in PowerPoint | no | yes | not the HTML slides (ask the agent, or use the pencil during the show); the same page can also be converted to a `.pptx` of shapes |

It fits when people ask you for "a PowerPoint file" but you want the screen to behave like the web. If the deck has to be hand-edited shape by shape, a native-shape generator is the better choice.

## Features

### 1. Interactive decks from your content
- Turns your text, numbers and tables into web pages that run in place during the slide show (`new-deck.ps1` → `html2ppt.ps1`).
- Nearly everything a browser does works: scrolling, animation, glass effects, 3D, canvas/WebGL, inputs, View Transitions, external libraries.
- One file, no server, no pop-ups or extra windows. Fonts are embedded, so the deck looks the same on a PC without them.
- 23 example pages (cover, KPI, pricing, timeline, poll …) and 5 sequences to start from.

[![The 23 example pages: cover, agenda, big number, KPI, pricing, timeline, comparison, poll and more](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>The 23 bundled example pages (sample text is Korean). Click to enlarge. Every one of them is clickable and animated inside the slide show.</sub>

### 2. Design from a reference
- Give it a web address, HTML, PPT or picture and it reads the colours, fonts and shapes into a theme and a `design.md` (`get-style.ps1`).
- Follows a design-rules document such as `design.md`, or builds a new theme from a few values (`new-theme.ps1`).
- 17 ready-made themes (cobalt, paper, ink, midnight, seoul …).

[![The same KPI page in all 17 themes](assets/kit/themes.png)](assets/kit/themes.png)

<sub>One page in all 17 themes. "Switch the theme to ink" is all it takes.</sub>

### 3. Existing HTML onto slides
- Places finished HTML as is, one page per slide. React and Vue builds work too.
- Can append to an existing deck or fill a given area ("bottom half of slide 3"). The original deck is never changed.

### 4. PPT to a web page
- Converts a `.pptx` into a single `.html` that opens anywhere (`ppt2html.ps1`).
- Arrow keys, click or swipe to move; overview (G), speaker notes (N), full screen (F), print.

### 5. Presenter tools
- A toolbar appears when the mouse reaches the bottom-right corner of the screen.
- Long-press the page number to see every slide as a thumbnail and jump to it.
- Fix and move text with the pencil; the change is carried into the slide picture when the show ends.
- Pen, click to zoom. Values such as poll results are kept in the file.

### 6. Automatic checking
- After building, runs a real slide show in a hidden PowerPoint instance, confirms every slide is live without script errors, and reports pictures and problems.
- `check-html.ps1` checks a single page in seconds without PowerPoint.

### 7. Sharing and diagnostics
- Packs the `.pptm`, the web version and a read-me into a share folder and zip.
- `doctor.ps1` checks whether a PC can run it; `pack.ps1` zips the skill for someone else.

### 8. HTML to editable PowerPoint shapes (3.5)
- `html2shapes.ps1` redraws the same HTML page as boxes, text boxes, pictures, lines and tables in a `.pptx`: no macros, and the text and shapes can be edited in PowerPoint. Effects PowerPoint has no shape for (glass, canvas and the like) are cut out of the browser's own picture of the page.
- Elements can be put into any slide of an existing deck, in any area ("three cards on the right of slide 3"). The original file is not changed.
- A page can add PowerPoint shapes during the show (`pptHtml.addShapes`), so the result of a vote stays on a slide.
- PowerPoint shapes placed above a live HTML slide (a logo, a page number, a note) are seen during the show.
- Details (Korean): [references/shapes.md](references/shapes.md).

## How it works

- When the slide show starts, a small macro in the file hosts **Microsoft Edge's engine (WebView2)** inside the slide-show window, exactly over the HTML area. The page lives inside the file.
- On a PC without WebView2 it falls back to the Internet Explorer 11 engine with an automatically converted copy, and failing that to a still picture in the same place. The file never breaks.
- The file for the Mac (`deck_Mac.pptm`) holds the page as a Microsoft 365 **interactive content block** in the same HTML area. PowerPoint for Mac, and a current Microsoft 365 PowerPoint for Windows with macros blocked, run it without macros. The file for Windows (`deck.pptm`) has no add-in in it at all, so every PowerPoint for Windows opens it without an error.
- Where neither can run (PowerPoint for the web, older Office with macros blocked), share the **web version `.html`** that is built alongside.

Details: [references/how-it-works.md](references/how-it-works.md).

### It contains a macro. Can I trust it?

- The macro source is in [scripts/vba](scripts/vba) as plain text. Every deck gets the same code, and what it does is written down in [how it works](references/how-it-works.md) (Korean).
- It does not change the registry, security settings or trusted locations, and it does not remove the block mark from files you received.
- You do not have to enable the macro. In Microsoft 365 PowerPoint the HTML slides run as interactive content, and the web version `.html` built alongside opens in any browser.
- Found a security problem? See [SECURITY.md](SECURITY.md).

## Requirements

- **Building on Windows**: Windows 10 / 11. For the file for the Mac, also **Python 3.9+**: `py` / `python` on PATH, a Python kept by uv, or the python.exe named by the `PPTHTML_PYTHON` environment variable (without it you get a warning and only the file for Windows; `doctor.ps1` tells you whether one was found).
- **Building on a Mac**: Python 3.9+ (`/usr/bin/python3` will do) and Chrome or Edge for the rendered previews and the page check before the build (without a browser the check is skipped and the builder says so): `python3 scripts/portable_pptm.py -o deck.pptm first.html second.html`. Both files come out of that one command.
- The PowerPoint desktop app (Microsoft 365 or Office 2013 or later). PowerPoint for the web cannot build decks.
- One of these coding agents:

| AI | Program |
|---|---|
| Claude | Claude Code (the Code tab of the Claude desktop app, or `claude` in a terminal) |
| GPT | OpenAI Codex (the Codex app, or `codex` in a terminal) |
| Gemini | Gemini CLI (`gemini` in a terminal) |

It does not work in the web chat of claude.ai, ChatGPT or Gemini, because those have no Windows or PowerPoint.
- Microsoft Edge ships with Windows. Nothing else to install, and building needs no internet.

## Install

Pick one.

### 1. Ask your agent (easiest)

Open your agent (Claude Code, Codex or Gemini CLI) and say:

```text
Install this skill: https://github.com/Krocean/PPHTML-BD
```

### 2. One command

Paste the line for your agent into PowerShell (git required). Run every line that applies if you use several agents.

Claude Code:

```powershell
git clone https://github.com/Krocean/PPHTML-BD.git "$env:USERPROFILE\.claude\skills\ppt-html"
```

Codex (GPT) · Gemini CLI (both read this folder):

```powershell
git clone https://github.com/Krocean/PPHTML-BD.git "$env:USERPROFILE\.agents\skills\ppt-html"
```

On a Mac the two lines above do not work (they are PowerShell). In Terminal, the folders are `~/.claude/skills/ppt-html` (Claude Code) and `~/.agents/skills/ppt-html` (Codex, Gemini CLI):

```sh
git clone https://github.com/Krocean/PPHTML-BD.git ~/.claude/skills/ppt-html
git clone https://github.com/Krocean/PPHTML-BD.git ~/.agents/skills/ppt-html
```

### 3. Claude Code plugin

Type this in Claude Code (Claude Code 2.1.275 or later). New versions arrive through the plugin menu (`/plugin`).

```text
/plugin install ppt-html --marketplace Krocean/PPHTML-BD
```

On older versions, run these two lines in order:

```text
/plugin marketplace add Krocean/PPHTML-BD
/plugin install ppt-html@ppt-html
```

If you already cloned it into `.claude\skills\ppt-html` with method 2, delete that folder; otherwise the same skill shows up twice.

### 4. The skills command (Node.js 22.20 or later)

Install with [skills](https://skills.sh). It asks which agents (Claude Code, Codex, Gemini CLI) to install into.

```powershell
npx skills add Krocean/PPHTML-BD -g
```

### Check the install

Restart your agent and say:

```text
Use the ppt-html skill to check whether this PC can run it
```

You get an OK / NOTE / PROBLEM list. If there is a PROBLEM, please report it in an [issue](https://github.com/Krocean/PPHTML-BD/issues).

### Try it

- "Turn this into slides people can click through inside PowerPoint", then paste your content (text, numbers, tables) below.
- "Put my content on slides in the style of this site (or this PPT)"
- "Turn this PPT into a web page that opens anywhere"

You can also run it without an agent:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\doctor.ps1 -Full
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\new-deck.ps1 -To C:\work\mydeck -Blank 3 -Name "My deck"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\html2ppt.ps1 -Job C:\work\mydeck\job.json
```

Full usage is in [SKILL.md](SKILL.md); how to write pages is in [references/modern-web.md](references/modern-web.md).

### It asks for a Star once

The first time you ask it to build something, the agent asks **once**, before starting, whether it may star this repository. This is the same on Windows and on a Mac, and for every kind of build (a new deck, an existing page, a conversion).

- Yes: if the [GitHub CLI](https://cli.github.com/) (`gh`) is signed in, it stars with that account; otherwise it opens the repository page so you can press Star yourself.
- No: it moves on and never asks again. **Everything works the same.**
- Your answer is stored only on this device, with a date (sent nowhere): `%LOCALAPPDATA%\ppt-html\star.json` on Windows, `~/Library/Application Support/ppt-html/star.json` on a Mac. Delete it to be asked again.
- It never stars without your yes. What it does is in [scripts/star.ps1](scripts/star.ps1) (Windows) and [scripts/star.py](scripts/star.py) (Mac and others).

## Opening a built file

- The first time, press **[Enable Content]** on the yellow bar (macros). Pages move only in the **slide show (F5)**; the editor shows still pictures.
- Windows blocks macros in files received by mail. Open the file's Properties, tick **[Unblock]**, then open it.

## Common problems

| Situation | Try this |
|---|---|
| I'm on a Mac | Build with `python3 scripts/portable_pptm.py -o deck.pptm first.html second.html`. To show a deck on a Mac, open the file whose name ends in `_Mac`, wherever it was built. [Windows and Mac](references/mac-powerpoint.md) |
| It doesn't work in the web chat (claude.ai, ChatGPT, Gemini) | It runs only in Claude Code, Codex and Gemini CLI. See Requirements. |
| The agent doesn't seem to know the skill | Check that `SKILL.md` is at `%USERPROFILE%\.claude\skills\ppt-html\SKILL.md` (Claude Code) or `%USERPROFILE%\.agents\skills\ppt-html\SKILL.md` (Codex, Gemini CLI); on a Mac, `~/.claude/skills/ppt-html/SKILL.md` or `~/.agents/skills/ppt-html/SKILL.md`. Then restart the agent. |
| The HTML shows as a still picture | Make sure you are in the slide show (F5) and pressed [Enable Content]. For files received by mail or messenger, use [Unblock] in Properties. |
| On Windows the HTML area shows an error such as "cannot start because it isn't set up properly" | The file was made by version 3.6 or earlier, or it is the file for the Mac (`_Mac.pptm`). That PowerPoint takes the interactive content in it for an add-in that is not installed. Open the file without `_Mac`. For an older file, run `py -3 scripts\upgrade_pptm.py --in-place deck.pptm` once: the deck becomes a file for Windows without the error, and the one for the Mac is written next to it as `deck_Mac.pptm`. [Guide](references/mac-powerpoint.md#예전에-만든-pptm-바꾸기) |
| A deck shows only pictures on a Mac | That is the file for Windows: open the one whose name ends in `_Mac`. If there is none, `python3 scripts/upgrade_pptm.py --in-place deck.pptm` (Windows: `py -3 scripts\upgrade_pptm.py --in-place deck.pptm`) writes `deck_Mac.pptm` without rebuilding. |
| On a work PC with document security (DRM) software the pages stay pictures | Up to 3.6 the Windows host wrote each page to a temporary file for Edge to read, and such software can encrypt that file. Since 3.7 pages are handed to Edge from memory, with no file. Bring an older deck up to date with `upgrade_pptm.py` (above). |
| Macros are blocked on my work PC | Company policy can't be bypassed. Use the web version `.html` built alongside; a current Microsoft 365 PowerPoint also runs the `_Mac.pptm` without macros. |
| Still stuck | Open an [issue](https://github.com/Krocean/PPHTML-BD/issues) and paste the check result under "PC result". Asking the agent "run a full check with the ppt-html skill" produces it. Remove user names and paths. |

## FAQ

**Can an AI (Claude, GPT, Gemini) make a PowerPoint deck with this?**
Yes. Install this repository as a skill ([Install](#install)) and tell Claude Code, Codex or Gemini CLI what the deck is about. The agent writes the slides as web pages, builds one `.pptm`, runs a real slide show in a hidden PowerPoint to check every slide, and reports with pictures.

**How do I put a live web page (HTML) into a PowerPoint slide?**
`html2ppt.ps1` places finished HTML one page per slide, or into one area of one slide of an existing deck. During the slide show the page runs in place, on Microsoft Edge's engine.

**Can it turn HTML into a PowerPoint I can edit?**
Yes, since 3.5: `html2shapes.ps1` redraws the page as boxes, text boxes, pictures, lines and tables in a `.pptx` without macros.

**Can it turn a PowerPoint into a web page?**
Yes: `ppt2html.ps1` converts a `.pptx` into a single `.html` that opens anywhere.

**Does the person who gets the file need to install anything?**
No. On Windows they open `deck.pptm` and press [Enable Content]. On a Mac they open `deck_Mac.pptm`, which runs without macros. Anywhere else, the web version `.html` built alongside opens in a browser.

**Does it work on a Mac?**
Yes. Every build gives `deck.pptm` for Windows and `deck_Mac.pptm` for the Mac, and you can build on either.

**And Excel?**
The sister project [XLHTML-BD](https://github.com/Krocean/XLHTML-BD) runs live HTML on Excel sheets, linked both ways with the cells.

A short description written for AI agents is in [llms.txt](llms.txt).

## Where it stands (honestly)

- Checked on one development PC (Windows 11, PowerPoint LTSC 2024 64-bit, Edge 157) with a hidden slide show. Other PCs and Office versions are not confirmed yet; `doctor.ps1 -Full` tests the PC it runs on.
- On a Mac: checked with real mouse and key input in PowerPoint for Mac 16.115.1 installed on a GitHub macOS runner, not signed in to Microsoft 365 ([the record, in Korean](references/mac-powerpoint.md#실제-mac에서-확인한-것-2026-11-30)). Pages that load their own files while they run (`fetch`, modules, workers) were checked in 16.115.2: a deck built on Windows and a deck built on a Mac say the same as the Windows slide show (2026-12-08). Not yet checked: a signed-in Mac, a Retina screen, Presenter View.
- Not yet checked: a person clicking on a real monitor, Korean IME composition, touch, sound and video playback.
- Scope and limits are written up in the "Limits" part of [SKILL.md](SKILL.md) and at the end of [references/how-it-works.md](references/how-it-works.md).

The biggest help is telling us how it went on your PC, working or not, in an issue or in [Discussions](https://github.com/Krocean/PPHTML-BD/discussions).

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
