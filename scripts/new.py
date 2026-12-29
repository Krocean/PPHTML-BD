#!/usr/bin/env python3
"""Starts a deck: a folder with the design kit, numbered pages that link to each other, and a job file.

  python3 pptm.py new talk "Why now" "What we do" Ask    empty pages with these titles, to design freely
  python3 pptm.py new talk 5                             five empty pages
  python3 pptm.py new talk review                        the example pages of a recipe, to rework
  python3 pptm.py new talk cover "Why now" kpi:Numbers   example pages by name (here one with a title) among empty ones
  python3 pptm.py new                                    lists the example pages, recipes and themes

--style takes a folder that "pptm.py style" has written, a theme of the kit or a theme file. Then: python3 pptm.py talk
"""

import argparse
import json
import os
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
        raise ValueError(f'{style}: neither a theme of the kit nor a folder or file with one ("pptm.py new" lists the themes)')
    shutil.copytree(ASSETS / 'kit', folder / 'kit', ignore=shutil.ignore_patterns('*.png'), dirs_exist_ok=True)
    if given.is_dir():
        shutil.copytree(given, folder / 'design', dirs_exist_ok=True)
    if not themes:
        return style
    name = re.sub(r'^theme-', '', themes[-1].stem)
    shutil.copy(themes[-1], folder / f'kit/theme-{name}.css')
    return name


def main(args=None):
    parser = argparse.ArgumentParser(prog='pptm.py new', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('folder', nargs='?', help='the folder of the deck')
    parser.add_argument('pages', nargs='*', help='titles, a number, a recipe or names of example pages (default: three empty pages)')
    parser.add_argument('--style', help='a folder of "pptm.py style", a theme or a theme file')
    parser.add_argument('--name', help='the name of the deck (default: that of the folder)')
    parser.add_argument('--no-nav', action='store_true', help='pages without the menu at the top')
    parser.add_argument('--force', action='store_true', help='write over pages that are there')
    args = parser.parse_args(args)
    if not args.folder:
        print(__doc__)
        show()
        return 0
    titles, recipes = ({x['id']: x for x in KNOWN[key]} for key in ('templates', 'recipes'))
    plan, theme = [], args.style
    for asked in args.pages or ['3']:
        kind, _, title = asked.partition(':')
        if asked in recipes:
            theme = theme or recipes[asked]['theme']
            plan += [(k, titles[k]['title']) for k in recipes[asked]['pages'].split(',')]
        elif asked.isdigit():
            plan += [('blank', f'{len(plan) + n}장') for n in range(1, int(asked) + 1)]
        else:
            plan.append((kind, title or titles[kind]['title']) if kind in titles else ('blank', asked))
    folder = Path(args.folder)
    name = args.name or folder.resolve().name
    try:
        theme = look(theme or 'cobalt', folder)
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
        what = json.loads(job.read_text(encoding='utf-8-sig')) if job.exists() and not args.force else {'out': name + '.pptm', 'htmlDir': 'pages', 'pages': []}
        what = {'pages': [], **(what if isinstance(what, dict) else {'pages': what})}       # as pptm.py takes them
        files = [(Path(os.path.relpath(folder / 'pages', folder / what.get('htmlDir', ''))) / f).as_posix() for f in files]
        what['pages'] += [f for f in files if f not in [p if isinstance(p, str) else p.get('html') for p in what['pages']]]
        job.write_bytes(json.dumps(what, ensure_ascii=False, indent=2).encode())
    except (ValueError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 1
    print(f'{folder / "pages"}, theme {theme}' + (', design/design.md holds the look to keep to' if (folder / 'design/design.md').is_file() else ''))
    print('\n'.join(f'  {file}  {title}' for file, (_, title) in zip(files, plan)))
    print(f'Write the pages, then: pptm.py {folder}')
    return 0
