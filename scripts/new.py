#!/usr/bin/env python3
"""Starts a deck: a folder with the design kit, numbered pages that link to each other, and a job file.

  python3 new.py talk "Why now|What we do|Ask"      empty pages with these titles, to design freely
  python3 new.py talk 5                             five empty pages
  python3 new.py talk review                        the example pages of a recipe, to rework
  python3 new.py talk cover,blank:Why now,closing   example pages by name; blank is an empty one
  python3 new.py                                    lists the example pages, recipes and themes

--style takes a folder that style.py has written, a theme of the kit or a theme file. Then: python3 pptm.py talk
"""

import argparse
import json
import re
import shutil
import sys
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
KNOWN = json.loads((ASSETS / 'templates/index.json').read_text(encoding='utf-8'))


def js(value):
    return json.dumps(value, ensure_ascii=False).replace('<', '\\u003c')


def show():
    for head, key in (('Example pages', 'templates'), ('Recipes', 'recipes'), ('Themes', 'themes')):
        print(f'\n{head}:')
        for x in KNOWN[key]:
            print(f'  {x["id"]:<12} {x.get("title", "")}{" - " if "title" in x else ""}{x["what"]}' + (f'\n{"":15}{x["pages"]}  ({x["theme"]})' if 'pages' in x else ''))
    print(f'\nPictures: {ASSETS / "templates/gallery.png"}, {ASSETS / "kit/themes.png"}')


def look(style, folder):
    """Copies the kit, with the theme that style names, and returns the theme's name."""
    given = Path(style)
    themes = sorted(given.glob('theme-*.css'), key=lambda p: p.stat().st_mtime) if given.is_dir() else [given] if given.is_file() else []
    if given.is_dir() and not themes or not themes and not (ASSETS / f'kit/theme-{style}.css').is_file():
        raise ValueError(f'{style}: neither a theme of the kit nor a folder or file with one (python3 new.py lists the themes)')
    shutil.copytree(ASSETS / 'kit', folder / 'kit', ignore=shutil.ignore_patterns('*.png'), dirs_exist_ok=True)
    if given.is_dir():
        shutil.copytree(given, folder / 'design', dirs_exist_ok=True)
    if not themes:
        return style
    name = re.sub(r'^theme-', '', themes[-1].stem)
    shutil.copy(themes[-1], folder / f'kit/theme-{name}.css')
    return name


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('folder', nargs='?', help='the folder of the deck')
    parser.add_argument('pages', nargs='?', default='3', help='a number, titles with | between them, a recipe, or names of example pages')
    parser.add_argument('--style', help='a folder of style.py, a theme or a theme file')
    parser.add_argument('--name', help='the name of the deck (default: that of the folder)')
    parser.add_argument('--no-nav', action='store_true', help='pages without the menu at the top')
    parser.add_argument('--force', action='store_true', help='write over pages that are there')
    args = parser.parse_args(args)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if not args.folder:
        print(__doc__)
        show()
        return 0
    titles, recipe = {t['id']: t['title'] for t in KNOWN['templates']}, next((r for r in KNOWN['recipes'] if r['id'] == args.pages), {})
    asked = [f'blank:{t}' for t in args.pages.split('|')] if '|' in args.pages else ['blank'] * int(args.pages) if args.pages.isdigit() else recipe.get('pages', args.pages).split(',')
    plan = [(name.strip(), title.strip() or titles.get(name.strip()) or f'{n}장') for n, (name, _, title) in enumerate((a.partition(':') for a in asked), 1)]
    folder = Path(args.folder)
    name = args.name or folder.resolve().name
    try:
        for kind, _ in plan:
            if kind not in titles and kind != 'blank':
                raise ValueError(f'{kind}: no such example page or recipe (python3 new.py lists them)')
        theme = look(args.style or recipe.get('theme') or 'cobalt', folder)
        nav = '' if args.no_nav else 'PH.nav({ brand: %s, links: %s, page: %%d });' % (js(name).replace('%', '%%'), js([[t, n] for n, (_, t) in enumerate(plan, 1)]).replace('%', '%%'))
        (folder / 'pages').mkdir(exist_ok=True)
        files = []
        for n, (kind, title) in enumerate(plan, 1):
            files.append(f'{n:02}-{kind}.html')
            file = folder / 'pages' / files[-1]
            if file.exists() and not args.force:
                print(f'  {file} is there and stays (--force writes over it)')
                continue
            text = (ASSETS / ('page-blank.html' if kind == 'blank' else f'templates/{kind}.html')).read_text(encoding='utf-8')
            text = text.replace('{{TITLE}}', escape(title)).replace('{{LABEL}}', escape(name)).replace('theme-cobalt.css', f'theme-{theme}.css')
            text = re.sub(r'PH\.nav\(\{.*\}\);', lambda _: nav and nav % n, text)
            text = re.sub(r'data-goto="(\d+)"', lambda m: f'data-goto="{min(int(m[1]), len(plan))}"', text)
            file.write_bytes(text.encode())
        job = folder / 'job.json'
        if args.force or not job.exists():
            job.write_bytes(json.dumps({'out': name + '.pptm', 'htmlDir': 'pages', 'pages': files}, ensure_ascii=False, indent=2).encode())
    except (ValueError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 1
    print(f'{folder}: {len(plan)} pages in pages/, theme {theme}' + (', design/design.md holds the look to keep to' if (folder / 'design/design.md').is_file() else ''))
    print(f'Write the pages, then: python3 {Path(__file__).with_name("pptm.py")} {folder}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
