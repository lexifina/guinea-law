"""Constitutive Act of the African Union (French text) as a reference text in a country repo.

    python -X utf8 au_constitutive_act.py --repo DIR --named "<provision that names it>" [--pdf FILE] [--commit]

Reads the proof-read transcription tools/constitution/sources/acte-constitutif-de-l-union-africaine.md (made from the
AU certified copy, a page scan, checked word by word against two OCR readings; first published in
lexifina/cote-divoire-law) and splits it at its "# " headings into
international/constitutive-act-of-the-african-union/{preamble.md, art-001.md .. art-033.md, closing.md} plus a
README.md. --pdf checks that the official scan still has the sha256 the transcription was made from. --commit makes
one commit (Kind: reference, author the OAU Assembly, author date noon 2001-05-26, the Act's entry into force).
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SRC = 'tools/constitution/sources/acte-constitutif-de-l-union-africaine.md'
DIR = 'international/constitutive-act-of-the-african-union'
URL = 'https://au.int/sites/default/files/treaties/7758-treaty-0021_-_CONSTITUTIVE_ACT_OF_THE_AFRICAN_UNION_F.pdf'
SHA = '14f1002afa5aaa7766ffbbd29b962504fca44df4fe36e64e6ff5e89d741adee9'


def split(text):
    out, name, buf = {}, None, []
    for line in text.splitlines(keepends=True):
        m = re.match(r'# (.+)', line)
        if m:
            if name:
                out[name] = ''.join(buf).rstrip('\n') + '\n'
            h = m.group(1).strip()
            if h == 'Préambule':
                name = 'preamble.md'
            elif h == 'Article premier':
                name = 'art-001.md'
            elif h.startswith('Article '):
                name = 'art-%03d.md' % int(h.split()[1])
            else:
                name = 'closing.md'
            buf = []
        buf.append(line)
    out[name] = ''.join(buf).rstrip('\n') + '\n'
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--named', required=True)
    ap.add_argument('--pdf')
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    if a.pdf and hashlib.sha256(Path(a.pdf).read_bytes()).hexdigest() != SHA:
        sys.exit('official scan changed: transcription must be re-checked')
    files = split((a.repo / SRC).read_text(encoding='utf-8'))
    arts = sorted(k for k in files if k.startswith('art-'))
    if arts != ['art-%03d.md' % i for i in range(1, 34)] or 'preamble.md' not in files or 'closing.md' not in files:
        sys.exit('unexpected structure: %d articles' % len(arts))
    files['README.md'] = (
        "# Acte constitutif de l'Union africaine\n\n"
        f"Reference text: an international instrument named by the Constitution ({a.named}). It is not this "
        "state's own\nlegislation; it is held here because the Constitution relies on it.\n\n"
        "- Instrument: Organisation of African Unity (now African Union); adopted at Lomé on 11 July 2000, in force "
        "26 May 2001 (article 28).\n"
        f"- Text: French, from the African Union's certified copy (page scan, 19 pages), <{URL}>; sha256 of the scan "
        f"`{SHA}`.\n  Transcribed and checked word by word against two OCR readings of that scan, paragraph numbering "
        "read from the page images (transcription:\n  `" + SRC + "`).\n"
        "- The Protocol on Amendments to the Constitutive Act (2003) is not in force and is not included.\n"
        "- Files: `preamble.md`, `art-001.md` to `art-033.md` (one per article), `closing.md` (final clause).\n"
        "- Reproduce: `python -X utf8 tools/constitution/au_constitutive_act.py --repo . --named \"...\"`\n")
    d = a.repo / DIR
    d.mkdir(parents=True, exist_ok=True)
    for k, v in files.items():
        (d / k).write_bytes(v.encode('utf-8'))
    print(len(arts), 'articles')
    if not a.commit:
        return
    g = lambda *x, env=None: subprocess.run(['git', '-C', str(a.repo), *x], check=True, capture_output=True,
                                             text=True, env=env).stdout.strip()
    slug = g('remote', 'get-url', 'origin').rstrip('/').split('/')[-1].removesuffix('.git')
    g('add', DIR, SRC, 'tools/constitution/au_constitutive_act.py')
    msg = ("Acte constitutif de l'Union africaine: reference text named by the Constitution\n\n"
           "Acte constitutif de l'Union africaine (Organisation of African Unity; adopted at Lomé on 11 July 2000, "
           "in force 26 May 2001), French text from the\nAfrican Union's certified copy (page scan), transcribed "
           "and checked word by word against two OCR readings; preamble, 33 articles, final clause.\n"
           f"Named by the Constitution: {a.named}.\n"
           "Reproduce: python -X utf8 tools/constitution/au_constitutive_act.py --repo . --named \"...\"\n\n"
           f"Kind: reference\nIn-force: 2001-05-26\nSource: {URL}\nSource-sha256: {SHA}\n")
    env = dict(os.environ, GIT_AUTHOR_NAME="Assembly of Heads of State and Government of the OAU (Constitutive Act "
               "of the African Union)", GIT_AUTHOR_EMAIL='constitutive-act-2000@au.int.invalid',
               GIT_AUTHOR_DATE='2001-05-26T12:00:00+03:00',
               GIT_COMMITTER_DATE=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00'))
    g('-c', 'user.name=Lexifina', '-c', f'user.email={slug}@lexifina.com', 'commit', '-q', '-m', msg, env=env)
    print(g('rev-parse', 'HEAD'))


if __name__ == '__main__':
    main()
