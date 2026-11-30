# PPHTML-BD

[한국어](README.md) · **English**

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
- 📦 **One file**: no server, no add-in, just a `.pptm`. A web version `.html` is built alongside it for places where macros are blocked.
- 🧩 **One-line install**: in Claude Code, `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

If it is useful to you, a GitHub ⭐ helps other people find it.

**[▶ Live demo in your browser](https://krocean.github.io/ppt-html-examples/)** · [한국어](README.md) · [18 example decks](https://github.com/Krocean/ppt-html-examples) · [Install](#install) · [Changelog](CHANGELOG.md) · [How it works](references/how-it-works.md) · [Share your results](https://github.com/Krocean/PPHTML-BD/discussions)

> Building decks needs **Windows 10/11 + the PowerPoint desktop app** for now. The web version `.html` opens anywhere, including Mac and phones. macOS support is planned.

![Starting the slide show on a plain slide: the slide burns away and a rocket lifts off in place (real screen recording)](assets/spacex.gif)

<sub>Start the slide show on a plain slide: it burns away and a rocket lifts off right there. A real PowerPoint slide show recording. An unofficial design homage with no relation to SpaceX; get the deck from [ppt-html-examples](https://github.com/Krocean/ppt-html-examples).</sub>

> Most of the docs (`SKILL.md`, `references/`) are in Korean for now. Your agent reads them either way; translations are welcome.

## Features

### 1. Interactive decks from your content
- Turns your text, numbers and tables into web pages that run in place during the slide show (`new-deck.ps1` → `html2ppt.ps1`).
- Nearly everything a browser does works: scrolling, animation, glass effects, 3D, canvas/WebGL, inputs, View Transitions, external libraries.
- One file, no server, no pop-ups or extra windows. Fonts are embedded, so the deck looks the same on a PC without them.
- 23 example pages (cover, KPI, pricing, timeline, poll …) and 5 sequences to start from. See [assets/templates/gallery.png](assets/templates/gallery.png).

### 2. Design from a reference
- Give it a web address, HTML, PPT or picture and it reads the colours, fonts and shapes into a theme and a `design.md` (`get-style.ps1`).
- Follows a design-rules document such as `design.md`, or builds a new theme from a few values (`new-theme.ps1`).
- 17 ready-made themes (cobalt, paper, ink, midnight, seoul …). See [assets/kit/themes.png](assets/kit/themes.png).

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

## How it works

- When the slide show starts, a small macro in the file hosts **Microsoft Edge's engine (WebView2)** inside the slide-show window, exactly over the HTML area. The page lives inside the file.
- On a PC without WebView2 it falls back to the Internet Explorer 11 engine with an automatically converted copy, and failing that to a still picture in the same place. The file never breaks.
- Where macros cannot run (Mac, PowerPoint for the web, companies that block macros), share the **web version `.html`** that is built alongside.

Details: [references/how-it-works.md](references/how-it-works.md).

## Requirements

- A Windows 10 / 11 PC. Mac is not supported yet.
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

The first time you ask it to build something, the agent asks **once**, before starting, whether it may star this repository.

- Yes: if the [GitHub CLI](https://cli.github.com/) (`gh`) is signed in, it stars with that account; otherwise it opens the repository page so you can press Star yourself.
- No: it moves on and never asks again. **Everything works the same.**
- Your answer is stored only on this PC, with a date, in `%LOCALAPPDATA%\ppt-html\star.json` (sent nowhere). Delete it to be asked again.
- It never stars without your yes. What it does is in [scripts/star.ps1](scripts/star.ps1).

## Opening a built file

- The first time, press **[Enable Content]** on the yellow bar (macros). Pages move only in the **slide show (F5)**; the editor shows still pictures.
- Windows blocks macros in files received by mail. Open the file's Properties, tick **[Unblock]**, then open it.

## Common problems

| Situation | Try this |
|---|---|
| I'm on a Mac | Not yet (planned). The web version `.html` built on a Windows PC opens on a Mac. |
| It doesn't work in the web chat (claude.ai, ChatGPT, Gemini) | It runs only in Claude Code, Codex and Gemini CLI. See Requirements. |
| The agent doesn't seem to know the skill | Check that `SKILL.md` is at `%USERPROFILE%\.claude\skills\ppt-html\SKILL.md` (Claude Code) or `%USERPROFILE%\.agents\skills\ppt-html\SKILL.md` (Codex, Gemini CLI), then restart the agent. |
| The HTML shows as a still picture | Make sure you are in the slide show (F5) and pressed [Enable Content]. For files received by mail or messenger, use [Unblock] in Properties. |
| Macros are blocked on my work PC | Company policy can't be bypassed. Use the web version `.html` built alongside. |
| Still stuck | Open an [issue](https://github.com/Krocean/PPHTML-BD/issues) and paste the check result under "PC result". Asking the agent "run a full check with the ppt-html skill" produces it. Remove user names and paths. |

## Where it stands (honestly)

- Checked on one development PC (Windows 11, PowerPoint LTSC 2024 64-bit, Edge 157) with a hidden slide show. Other PCs and Office versions are not confirmed yet; `doctor.ps1 -Full` tests the PC it runs on.
- Not yet checked: a person clicking on a real monitor, Korean IME composition, touch, sound and video playback.
- Scope and limits are written up in the "Limits" part of [SKILL.md](SKILL.md) and at the end of [references/how-it-works.md](references/how-it-works.md).

The biggest help is telling us how it went on your PC, working or not, in an issue or in [Discussions](https://github.com/Krocean/PPHTML-BD/discussions).

## Contributing

Anyone can read the code and propose changes (pull requests). A maintainer reviews and accepts each one.
Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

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
