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

- 📦 **ファイルひとつ**：同じ `.pptm` が Windows でも Mac でも PowerPoint でそのまま動きます。サーバーもインストールも不要、ファイルを送るだけです。
- ⚡ **速い**：1 ページなら 2 秒ほど、10 ページでも 5 秒ほどでできます（遅い PC では 2〜3 倍）。次のスライドは先に用意されるので、スペースキーを押せばすぐ進みます。
- ✏️ **編集は言葉で**：「3 枚目の数字を変えて」「このサイトの雰囲気にして」と言えば AI が直します。発表中も鉛筆ツールで文字をその場で直せます。
- 🎨 **すぐ使える素材**：サンプルページ 23 種、テーマ 17 種、構成セット 5 種（投資ピッチ、四半期報告、製品発表、業務報告、会議）。
- 🧩 **インストールは 1 行**：Claude Code で `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

役に立ったら GitHub の ⭐ をひとつお願いします。ほかの人がこのツールを見つける助けになります。

**[▶ ブラウザですぐ見る](https://krocean.github.io/ppt-html-examples/)** · [サンプルデッキ 18 本](https://github.com/Krocean/ppt-html-examples) · [ジャンル別サンプル 100 本](https://github.com/Krocean/ppt-html-100-decks) · [インストール](#インストール) · [変更履歴](CHANGELOG.md) · [使ってみた結果を共有](https://github.com/Krocean/PPHTML-BD/discussions)

![普通のスライドでスライドショーを始めると、スライドが燃え落ちてその場でロケットが打ち上がる（実際の録画）](assets/spacex.gif)

<sub>実際の PowerPoint スライドショーの録画です。SpaceX とは無関係な非公式のデザインオマージュです。</sub>

> 詳しい文書（`SKILL.md`、`references/`）は今のところ韓国語が中心ですが、AI はそのまま読めます。全体の説明は [English README](README-EN.md) をご覧ください。翻訳の協力も歓迎します。

> **姉妹プロジェクト: [XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** は、Excel のシートの上で HTML ページをそのまま動かし、セルと双方向につなぎます。
>
> **ジャンル別サンプル 100 本: [ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** は、事業計画書、四半期報告、ポートフォリオ、論文審査、授業、集まりの進行など、発表のジャンル 100 種類を 1 本ずつ作ったサンプル集です。[ブラウザで一覧を見て](https://krocean.github.io/ppt-html-100-decks/)ダウンロードするか、AI ツールに「このリポジトリのいちばん近いサンプルを参考に作って」と頼めます。サンプルの内容は韓国語です。

## ほかの方法と何が違うのか

| | HTML スライド | 図形で作る PPTX | **ppt-html** |
|---|---|---|---|
| 受け取るファイル | `.html` | `.pptx` | `.pptm` ひとつ（必要なら Web 版 `.html` も） |
| 発表する場所 | ブラウザ | PowerPoint | PowerPoint のスライドショー（Windows・Mac） |
| スクロール・入力欄・Canvas・WebGL | できる | PowerPoint のアニメーションと画面切り替えまで | できる（スライドショーの中で） |
| 既存の PPT に差し込む | 別に開く必要がある | できる | できる（好きなスライドの好きな位置に） |
| PowerPoint で図形として直接直す | できない | できる | HTML スライドは AI に頼むか、発表中に鉛筆で直す。同じページを図形にした `.pptx` も作れる |

「PowerPoint のファイルでください」と言われるけれど、画面は Web のように動かしたい。そんなときに合います。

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

**3. skills コマンド**（Node.js 22.20 以上）：`npx skills add Krocean/PPHTML-BD -g`

**4. git**：Claude Code は `.claude`、Codex と Gemini CLI は `.agents` のフォルダーに入れます。新しい版は、そのフォルダーで `git pull` すれば入ります。

```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.claude/skills/ppt-html"
```
```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.agents/skills/ppt-html"
```

入れたら AI を再起動して「この内容を、PPT の中でクリックできる画面にして」と頼み、その下に文章・数字・表を貼り付けます。

**必要なもの**：作るときは Chrome か Edge と、Python 3.9 以上（Windows にない場合は自動で取得します。15 MB、管理者権限なし）。PowerPoint は見るときだけ必要です。claude.ai・ChatGPT・Gemini の Web チャットでは動きません。

初めて使うとき、AI がこのリポジトリに Star を付けてよいか一度だけ尋ねます。断っても機能は同じで、二度と尋ねません。許可なく付けることはありません（[star.py](scripts/star.py)）。

## 直接使う

コマンドはひとつです。Windows は `scripts\pptm.cmd`、Mac・Linux は `python3 scripts/pptm.py`。Windows では HTML ファイルを `pptm.cmd` にドロップしても作れます。

| やりたいこと | コマンド |
|---|---|
| HTML を PPT に | `pptm.cmd first.html second.html -o talk.pptm`（フォルダーでも可） |
| 新しいデッキを始める | `pptm.cmd new talk "背景" "解決策" "数字"` → ページを書く → `pptm.cmd talk` |
| 既存の PPT に入れる | `pptm.cmd deck.pptx first.html` |
| 見る・測る | `pptm.cmd talk --check --pictures shots` · `pptm.cmd talk --smooth` |
| デザインを読み取る | `pptm.cmd style https://example.com --name brand` |
| Web 版・編集できる図形 | `--web` · `--shapes` を付ける |
| 以前のデッキを新しい 1 ファイルに | `pptm.cmd old.pptm` |
| このパソコンで使えるか | `pptm.cmd --doctor` |

## できること

[![サンプルページ 23 種：表紙、目次、大きな数字、KPI、料金表、タイムライン、比較、投票など](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>同梱のサンプルページ 23 種（サンプルの文章は韓国語）。どれもスライドショーの中でクリックでき、動きます。</sub>

- **書いたまま載ります。** React・Vue のビルド結果も載り、reveal.js や Marp のように 1 ファイルに何枚も入ったデッキは 1 枚ずつスライドに分かれます。フォント・画像・CDN のライブラリーは作るときにファイルへ入るので、会場にインターネットがなくても動きます。
- **スペースキーで自然に進みます。** 長いページは下へスクロールし、最後まで来たら次のスライドへ。ページをクリックしたあとでも同じです。
- **デザインを参考から作る**：URL・HTML・PPT・画像から色・フォント・形を読み取り、テーマと `design.md` にします。
- **発表中のツール**：マウスを右下の隅に持っていくと、文字を直す鉛筆、ペン、拡大、スライド一覧が出ます。Windows では直した内容や投票結果がファイルに残ります。
- **なめらかさを測る**：`--smooth` が 4K で毎秒何回描かれるかをスライドごとに測り、遅い理由も教えます。
- **編集できる図形にする**：同じページを四角・テキストボックス・表にした `.pptx` を作ります。既存のスライドに要素だけ入れることもできます。

[![同じ KPI ページに 17 種のテーマを適用したところ](assets/kit/themes.png)](assets/kit/themes.png)

<sub>同じページに 17 種のテーマを適用したところ。「テーマを ink に変えて」のひとことで変わります。</sub>

## 作ったファイルを開く

**スライドショー（F5）** で動きます。編集画面では静止画です。

- **Windows**：初回は黄色いバーの **[コンテンツの有効化]** を押します。メールなどで受け取ったファイルは、先にプロパティで **[許可する]**（ブロックの解除）にチェックします。
- **Mac**（Microsoft 365）：マクロについて一度聞かれますが、どちらを選んでも動きます。
- **それ以外**（スマートフォン、Web、マクロが禁止された PC）では同じ位置に画像が出ます。`--web` で作った `.html` を一緒に送ってください。
- 以前の版で作ったファイルが Mac で動かない、または Windows で「正しくセットアップされていないため」というエラーが出るときは、`pptm.cmd そのファイル.pptm` を一度実行してください。

## しくみ

ファイルの中に、ページと、それを動かす道がふたつ入っています。Windows では小さなマクロが **Microsoft Edge のエンジン（WebView2）** をスライドショーのウィンドウの中、HTML の位置にぴったり重ねます。Mac では PowerPoint 自身が同じページを Microsoft 365 の**対話型コンテンツ**として動かします。どちらも使えない場所では画像が出ます。

**マクロは信用できますか。** ソースは [dev/vba](dev/vba) にテキストのまま置いてあり、ファイルの中のものと同じことを `python3 dev/vba.py check` で確かめられます。レジストリ、セキュリティ設定、信頼できる場所は変更せず、ブロックを勝手に解除することもありません。セキュリティの問題を見つけたら [SECURITY.md](SECURITY.md) をご覧ください。

## いまの状態（正直に）

- **Mac**：実際の PowerPoint for Mac 16.115 で、本物のキーとマウスの入力で確認しました（GitHub の macOS 15 と 26、Apple シリコンと Intel、サインインなし）。音声、動画、インターネットへのリンクは PowerPoint for Mac がブロックするため、Mac のスライドショーでは動きません。
- **Windows**：この版（4.0）のファイルは、実際の Windows 版 PowerPoint ではまだ開いていません。中のマクロは 3.x とバイト単位で同じで、3.x のデッキは Windows 11 の PowerPoint で確認しました。

お使いの環境で動かした結果（動いても動かなくても）を [Issues](https://github.com/Krocean/PPHTML-BD/issues) で教えていただけるのがいちばんの助けです。

## ライセンス

[MIT](LICENSE)。同梱のフォントとビルドツールはそれぞれの公開ライセンスに従います：[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
