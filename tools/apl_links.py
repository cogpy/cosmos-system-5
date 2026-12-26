#!/usr/bin/env python3
"""
Read the links of A Pattern Language from the saved web pages in the cog253 repository.

    python3 tools/apl_links.py <path to cog253>      # writes torch_nnn/apl_links.json

Alexander opens each pattern by naming larger ones it helps to complete, and closes it by
naming smaller ones that complete it. On the pages the opening runs from the title to the
first picture and the closing runs from the last picture to the copyright line, so the two
kinds of link can be told apart. Only numbers, titles and headings are kept, none of the text.
"""

import html
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'torch_nnn' / 'apl_links.json'

# Page 56 is missing from the saved site. These come from the list of related patterns in
# markdown/apl/apl056.md, which does not say which are larger: the lower numbers are taken to be.
MISSING = {56: ([11, 49, 52], [59, 110, 119, 173])}


def read_index(root):
    """The 36 headings with their pattern numbers, and the 253 titles."""
    sequences, titles = [], {}
    lines = [line.strip() for line in (root / 'markdown/apl/aplbullets.md').read_text().split('\n')]
    for line, after in zip(lines, lines[1:] + ['']):
        pattern = re.match(r'\[(\d+)\s+([^\]]+)\]', line)
        if pattern and sequences:
            titles[int(pattern[1])] = pattern[2].strip()
            sequences[-1]['patterns'].append(int(pattern[1]))
        elif after == '---' and line and not line.startswith(('[', '#')):
            sequences.append({'heading': line, 'patterns': []})
    return sequences, titles


def words(title):
    """A title as a set of word stems, to compare titles that are misspelt or shortened."""
    return {w[:4] for w in re.findall(r'[A-Z]{3,}', re.sub(r"['’]", '', title.upper()))} - {'THE', 'AND', 'FOR'}


def resolve(name, number, titles):
    """The pattern a reference means. Its title decides, since the site has misprinted numbers."""
    stems = words(name)
    if not stems or stems & words(titles.get(number, '')):
        return number
    likeness = {n: len(stems & words(t)) / len(stems | words(t)) for n, t in titles.items()}
    best = max(likeness, key=likeness.get)
    if likeness[best] < 0.5:
        raise ValueError(f'{name!r} ({number}) matches no title')
    return best


def opening_and_closing(page):
    page = re.sub(r'(?is)<(script|style|head)\b.*?</\1>', '', page)
    page = re.sub(r'(?is)<a\b[^>]*href="?[^">]*?apl(\d+)\.htm[^>]*>(.*?)</a>',
                  lambda m: f'⟦{m[1]}|{re.sub("<[^>]+>", "", m[2])}⟧', page)
    page = re.sub(r'(?i)<img[^>]*>', '\n▣\n', page)
    page = re.sub(r'(?i)</?(p|div|t[drh]|table|br|hr|h\d|center|blockquote|li|ul)\b[^>]*>', '\n', page)
    lines = [re.sub(r'\s+', ' ', x).strip() for x in html.unescape(re.sub(r'<[^>]+>', '', page)).split('\n')]
    lines = [x for x in lines if x]
    lines = lines[:max(i for i, x in enumerate(lines) if x.startswith('A Pattern Language is'))]
    pictures = [i for i, x in enumerate(lines) if x == '▣']
    last = max((i for i in pictures if i < len(lines) - 1), default=0)
    return ' '.join(lines[:pictures[0]]), ' '.join(lines[last + 1:])


def references(text, own, titles):
    """Every pattern the text names: the linked ones, and capitals with a number whose link was lost."""
    found = []
    for m in re.finditer(r"⟦(\d+)\|([^⟧]*)⟧|((?:[A-Z][A-Z'’-]+[ ,]*)+)\((\d{1,3})\)", text):
        if m[1]:
            found.append(resolve(m[2], int(m[1]), titles))
        elif words(m[3]) & words(titles.get(int(m[4]), '')):
            found.append(int(m[4]))
    return [n for n in dict.fromkeys(found) if n != own]


def main(root):
    sequences, titles = read_index(root)
    assert [n for s in sequences for n in s['patterns']] == list(range(1, 254)) and len(sequences) == 36
    patterns = []
    for n in range(1, 254):
        if n in MISSING:
            larger, smaller = MISSING[n]
        else:
            page = (root / f'apl/apl{n}.htm').read_text(encoding='utf-8', errors='replace')
            larger, smaller = (references(t, n, titles) for t in opening_and_closing(page))
        patterns.append({'number': n, 'title': titles[n], 'larger': larger, 'smaller': smaller})
    rows = ',\n'.join('  ' + json.dumps(p, ensure_ascii=False) for p in patterns)
    heads = ',\n'.join('  ' + json.dumps(s, ensure_ascii=False) for s in sequences)
    OUT.write_text(f'{{"sequences": [\n{heads}\n],\n"patterns": [\n{rows}\n]}}\n', encoding='utf-8')
    print(f"{OUT.name}: {sum(len(p['larger']) for p in patterns)} links to larger patterns, "
          f"{sum(len(p['smaller']) for p in patterns)} to smaller")


if __name__ == '__main__':
    main(Path(sys.argv[1]))
