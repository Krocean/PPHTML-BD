# PPHTML-BD

[한국어](README.md) · [English](README-EN.md) · [简体中文](README-ZH.md) · **日本語**

<h2>PPT を HTML に変換してもどうにも野暮ったいので、<br>HTML をそのまま PPT に突っ込みました。</h2>

<h3>編集はとことん簡単に。</h3>

[![release](https://img.shields.io/github/v/release/Krocean/PPHTML-BD?label=release)](https://github.com/Krocean/PPHTML-BD/releases)
[![GitHub stars](https://img.shields.io/github/stars/Krocean/PPHTML-BD?style=flat)](https://github.com/Krocean/PPHTML-BD/stargazers)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757)](#インストール)

![PowerPoint の編集画面からスライドショーを始めると、各スライドがその場で動く Web ページになる（実際の録画）](assets/demo.gif)

<sub>実際の PowerPoint スライドショーを録画したものです。画面のデッキは各社とは無関係な非公式のデザインオマージュで、全 18 本は [ppt-html-examples](https://github.com/Krocean/ppt-html-examples) にあります。</sub>

PowerPoint のスライドショーの中で、今どきの Web ページがそのまま動きます。スクロール、アニメーション、ガラス効果、3D、Canvas/WebGL、入力欄。ブラウザでできることは、スライドの上でもできます。
AI（Claude Code、OpenAI Codex、Gemini CLI）に「この内容を、クリックして触れる発表資料にして」と頼むと `.pptm` が出てきます。

- ✏️ **編集は言葉で**：「3 枚目の数字を変えて」「このサイトの雰囲気にして」と言えば AI が直します。発表中も鉛筆ツールで文字をその場で直せます。
- 🎨 **すぐ使える素材**：サンプルページ 23 種、テーマ 17 種、構成セット 5 種（投資ピッチ、四半期報告、製品発表、業務報告、会議）。
- 📦 **ファイルひとつ**：サーバーもアドインも不要、`.pptm` ひとつだけ。マクロが禁止されている環境向けに Web 版 `.html` も一緒に出ます。
- 🧩 **インストールは 1 行**：Claude Code で `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

役に立ったら GitHub の ⭐ をひとつお願いします。ほかの人がこのツールを見つける助けになります。

**[▶ ブラウザですぐ見る](https://krocean.github.io/ppt-html-examples/)** · [サンプルデッキ 18 本](https://github.com/Krocean/ppt-html-examples) · [ジャンル別サンプル 100 本](https://github.com/Krocean/ppt-html-100-decks) · [インストール](#インストール) · [変更履歴](CHANGELOG.md) · [使ってみた結果を共有](https://github.com/Krocean/PPHTML-BD/discussions)

> **一度作ると、Windows 用と Mac 用の 2 つのファイルができます。** Windows で作っても Mac で作っても、Windows 用の `deck.pptm`（マクロ + Edge）と Mac 用の `deck_Mac.pptm`（Microsoft 365 の対話型コンテンツ）が一緒にでき、どちらも同じ画面で動きます。3.6 までは 1 つのファイルに入れていましたが、対話型コンテンツのない Windows 版 PowerPoint がそれをインストールされていないアドインとみなしてページの上にエラーを出すため、3.7 から分けました。Mac で `_Mac.pptm` を開くとマクロについて一度聞かれますが、どちらを選んでも HTML スライドは動きます（迷ったら **Disable Macros**）。HTML スライドをクリックしたあとは **Esc** を一度押してから矢印キーで進みます。

![普通のスライドでスライドショーを始めると、スライドが燃え落ちてその場でロケットが打ち上がる（実際の録画）](assets/spacex.gif)

<sub>実際の PowerPoint スライドショーの録画です。SpaceX とは無関係な非公式のデザインオマージュです。</sub>

> 詳しい文書（`SKILL.md`、`references/`）は今のところ韓国語が中心ですが、AI はそのまま読めます。全体の説明は [English README](README-EN.md) をご覧ください。翻訳の協力も歓迎します。

> **姉妹プロジェクト: [XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** は、Excel のシートの上で HTML ページをそのまま動かし、セルと双方向につなぎます。
>
> **ジャンル別サンプル 100 本: [ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** は、事業計画書、四半期報告、ポートフォリオ、論文審査、授業、集まりの進行など、発表のジャンル 100 種類を 1 本ずつ作ったサンプル集です。[ブラウザで一覧を見て](https://krocean.github.io/ppt-html-100-decks/)ダウンロードするか、AI ツールに「このリポジトリのいちばん近いサンプルを参考に作って」と頼めます。サンプルの内容は韓国語です。

## ほかの方法と何が違うのか

AI で発表資料を作る道は大きく二つあります。ブラウザで開く HTML スライドを作るか、図形でできた PPTX を作るか。ppt-html はその間にあります。ファイルは PowerPoint、画面は Web ページです。

| | HTML スライド | 図形で作る PPTX | **ppt-html** |
|---|---|---|---|
| 受け取るファイル | `.html` | `.pptx` | `.pptm` ひとつ（+ Web 版 `.html`） |
| 発表する場所 | ブラウザ | PowerPoint | PowerPoint のスライドショー |
| スクロール・入力欄・Canvas・WebGL | できる | PowerPoint のアニメーションと画面切り替えまで | できる（スライドショーの中で） |
| 既存の PPT に差し込む | 別に開く必要がある | できる | できる（好きなスライドの好きな位置に） |
| PowerPoint で図形として直接直す | できない | できる | HTML スライドはできない（AI に頼むか、発表中は鉛筆で） |

「PowerPoint のファイルでください」と言われるけれど、画面は Web のように動かしたい。そんなときに合います。図形をひとつずつ手で直す必要があるデッキなら、図形で作る方法のほうが向いています。

## 入っているもの

[![サンプルページ 23 種：表紙、目次、大きな数字、KPI、料金表、タイムライン、比較、投票など](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>同梱のサンプルページ 23 種（サンプルの文章は韓国語）。クリックで拡大。どれもスライドショーの中でクリックでき、動きます。</sub>

[![同じ KPI ページに 17 種のテーマを適用したところ](assets/kit/themes.png)](assets/kit/themes.png)

<sub>同じページに 17 種のテーマを適用したところ。「テーマを ink に変えて」のひとことで変わります。</sub>

- **自分の内容で触れる PPT を作る**：文章・数字・表を Web ページにして、スライドショーの中でその場で動かします。フォントもファイルに入るので、受け取った PC にフォントがなくても見た目は同じです。
- **デザインを参考から作る**：URL・HTML・PPT・画像を渡すと、色・フォント・形を読み取ってテーマと `design.md` にします。
- **既存の HTML を載せる**：完成した HTML をそのままスライドに載せます。React・Vue のビルド結果も載ります。既存の PPT の指定した位置にも入れられ、元のファイルは変わりません。
- **PPT を Web ページにする**：`.pptx` を、どこでも開ける `.html` ひとつに変換します。
- **発表中のツール**：ページ番号からサムネイルでジャンプ、鉛筆で文字修正、ペン、クリックで拡大。投票などで選んだ値はファイルに残ります。
- **HTML を編集できる図形にする**（3.5）：同じ HTML ページを四角・テキストボックス・画像・線・表として描き直した `.pptx` を作ります（`html2shapes.ps1`、マクロなし）。既存のデッキの指定したスライド・位置に要素だけを入れることもできます。スライドショー中にページが図形を追加でき（`pptHtml.addShapes`）、HTML の上に置いた PowerPoint の図形もショーで見えます。
- **自動チェック**：作ったあと、画面に出ない PowerPoint で本物のスライドショーを回し、スライドごとにエラーがないか確かめます。

## インストール

どれかひとつで大丈夫です。

**1. AI に任せる（いちばん簡単）**

```text
この skill をインストールして：https://github.com/Krocean/PPHTML-BD
```

**2. Claude Code プラグイン**（Claude Code 2.1.275 以上）

```text
/plugin install ppt-html --marketplace Krocean/PPHTML-BD
```

**3. skills コマンド**（Node.js 22.20 以上）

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

Mac（上の 2 行は PowerShell 用です。ターミナルではこちら。1 行目が Claude Code、2 行目が Codex · Gemini CLI）：

```sh
git clone https://github.com/Krocean/PPHTML-BD.git ~/.claude/skills/ppt-html
git clone https://github.com/Krocean/PPHTML-BD.git ~/.agents/skills/ppt-html
```

入れたら AI を再起動して「ppt-html skill でこの PC で使えるか点検して」と頼むと、OK / NOTE / PROBLEM の一覧が出ます。

### 初めて使うときに Star を一度だけ伺います

初めて何かを作ってほしいと頼むと、AI が作業を始める前に、このリポジトリに Star（★）を付けてよいか**一度だけ**尋ねます。Windows で作っても Mac で作っても、PPT の作成・既存の HTML の掲載・変換のどれでも同じです。

- 「はい」の場合：[GitHub CLI](https://cli.github.com/)（`gh`）でログインしていればそのアカウントですぐに付け、そうでなければリポジトリのページをブラウザで開きます（ご自身で押します）。
- 「いいえ」の場合：そのまま進み、二度と尋ねません。**機能は同じです。**
- 回答は日付と一緒にこの PC にだけ残ります（どこにも送りません）。Windows は `%LOCALAPPDATA%\ppt-html\star.json`、Mac は `~/Library/Application Support/ppt-html/star.json` です。このファイルを消すともう一度尋ねます。
- 許可なく付けることはありません。していることは [scripts/star.ps1](scripts/star.ps1)（Windows）と [scripts/star.py](scripts/star.py)（Mac など）でそのまま確認できます。

## 必要なもの

- **Windows で作る**：Windows 10 / 11 と PowerPoint デスクトップアプリ（Microsoft 365 または Office 2013 以降）。Mac 用のファイルも作るなら **Python 3.9 以上**も入れておきます。
- **Mac で作る**：Python 3.9 以上（macOS 付属の `/usr/bin/python3` でも可）：`python3 scripts/portable_pptm.py -o deck.pptm first.html second.html`
- Claude Code、OpenAI Codex、Gemini CLI のいずれか。claude.ai・ChatGPT・Gemini の Web チャットでは動きません。

## しくみ

- スライドショーが始まると、ファイルの中の小さなマクロが **Microsoft Edge のエンジン（WebView2）** をスライドショーのウィンドウの中、HTML の位置にぴったり重ねて表示します。ページはファイルの中に入っています。
- WebView2 がない PC では Internet Explorer 11 のエンジンと自動変換したコピーに切り替わり、それも無理なら同じ位置に静止画が出ます。ファイルは壊れません。
- Mac 用のファイル（`deck_Mac.pptm`）には、同じ位置にページを Microsoft 365 の**対話型コンテンツ**として入れます。PowerPoint for Mac や、マクロが禁止された新しい Microsoft 365 の Windows 版 PowerPoint は、マクロなしでこれを動かします。Windows 用のファイルにはアドインが一切入っていません。

### マクロが入っていますが、信用できますか

- マクロのソースは [scripts/vba](scripts/vba) にテキストのまま置いてあります。どのデッキにも同じコードが入ります。
- レジストリ、セキュリティ設定、信頼できる場所は変更しません。受け取ったファイルのブロックを勝手に解除することもありません。
- マクロを有効にしたくなければ、しなくて構いません。Microsoft 365 の PowerPoint では HTML スライドが対話型コンテンツとして動き、一緒に出る Web 版 `.html` はブラウザで開けます。
- セキュリティの問題を見つけたら [SECURITY.md](SECURITY.md) をご覧ください。

## いまの状態（正直に）

確認できているのは、開発に使っている Windows 11 の PC 1 台と、GitHub の macOS ランナーに入れた PowerPoint for Mac 16.115.1 だけです。ほかの PC や Office のバージョンはまだ確認できていません。確認した範囲と限界は [English README](README-EN.md#where-it-stands-honestly) にあります。お使いの PC で動かした結果（動いても動かなくても）を [Issues](https://github.com/Krocean/PPHTML-BD/issues) で教えていただけるのがいちばんの助けです。

## ライセンス

[MIT](LICENSE)。同梱のフォントとビルドツールはそれぞれの公開ライセンスに従います：[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
