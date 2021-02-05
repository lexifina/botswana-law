"""Adds the Constitution (Amendment) Act, 2022 (No. 29 of 2022) as its own dated version of the Constitution.

    python -X utf8 tools/constitution/act_29_2022.py --src DIR [--commit]

Act No. 29 of 2022 (assented 9 September 2022) amends section 58(2)(a) by substituting "61" for "57"; it came
into operation on a date appointed by Order. S.I. No. 93 of 2024, the Constitution (Amendment) Act (Date of
Commencement) Order, 2024 (published 4 September 2024), appoints 5 September 2024. Both are on Botswana e-Laws
as scans: https://elaws.gov.bw/PDF/Bulletin/2022Actpdf/029.pdf and
https://elaws.gov.bw/PDF/Bulletin/Botswana2024Pdfsi/093.pdf (the Order has a text layer; the Act was read with
Tesseract, eng, and the two operative sentences are checked below).

The repository's consolidation of 2026-10-19 already has "61", and its version of 2021-02-05 has "57"; between the
two, s 58 differs only in that word. So that the text read on any day between 5 September 2024 and 19 October 2026
is right, two commits are added on top of main, both touching constitution/s-058.md only:
  1. s 58 as before the Act ("57", the text of the 2021-02-05 version), In-force 2021-02-05, Kind: constitution;
  2. s 58 as amended by the Act ("61"), In-force 2024-09-05, Kind: amendment, author the Act.
After them the tree equals main's again. --src DIR holds 029.pdf's OCR text (act29.txt) and 093.pdf (si93_2024.pdf).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
F = 'constitution/s-058.md'
OLD = '(a) 57 Elected Members'
NEW = '(a) 61 Elected Members'


def git(*a, env=None, inp=None) -> str:
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, check=True, env=env,
                          input=inp).stdout.decode('utf-8')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', type=Path, required=True)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    act = re.sub(r'\s+', ' ', (a.src / 'act29.txt').read_text(encoding='utf-8'))
    if 'Section 58 of the Constitution is amended at subsection (2) (a)' not in act or '“57”' not in act \
            or '“61”' not in act or 'by Order published in the Gazette, appoint' not in act:
        sys.exit('Act No. 29 of 2022: operative words not found')
    import pypdf
    order = re.sub(r'\s+', ' ', pypdf.PdfReader(str(a.src / 'si93_2024.pdf')).pages[0].extract_text())
    if 'shall come into operation on 5th' not in order or 'September, 2024' not in order:
        sys.exit('S.I. 93 of 2024: commencement date not found')
    cur = git('show', f'HEAD:{F}')
    old_2021 = git('show', f'565eaebe5d83c787d1619782280be54cf00e95e1:{F}')
    if NEW not in cur or OLD not in old_2021 or cur.replace(NEW, OLD) != old_2021:
        sys.exit('s 58: current and 2021 texts differ by more than the amended word')
    print('checks: Act s 2 wording, Order commencement 5 September 2024, s 58 differs only in 57/61: ok')
    if not a.commit:
        return 0
    base = dict(os.environ, GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL='botswana-law@lexifina.com')
    base.pop('GIT_COMMITTER_DATE', None)
    for text, name, email, date, msg in [
        (old_2021, "Botswana e-Laws (Attorney General's Chambers)", 'publisher@elaws.gov.bw.invalid',
         '2021-02-05T12:00:00+0200',
         'Constitution: s 58 as in force before Act 29 of 2022\n\n'
         'Section 58(2)(a) with "57" Elected Members, as in the version in force from 2021-02-05, so that the\n'
         'amendment by the Constitution (Amendment) Act, 2022 is a dated version of its own (next commit).\n\n'
         'In-force: 2021-02-05\n'
         'Source: https://elaws.gov.bw/constitution-of-botswana/constitution-of-botswana/\n'
         'Kind: constitution\n'),
        (cur, 'Act 29 of 2022', 'act-2022-29@laws.bw.invalid', '2024-09-05T12:00:00+0200',
         'Constitution: s 58 (Act 29 of 2022)\n\n'
         'The Constitution (Amendment) Act, 2022 (No. 29 of 2022), s 2: in section 58(2)(a) "61" for "57".\n'
         'In operation on 5 September 2024 under the Constitution (Amendment) Act (Date of Commencement)\n'
         'Order, 2024 (S.I. No. 93 of 2024).\n\n'
         'In-force: 2024-09-05\n'
         'Source: https://elaws.gov.bw/PDF/Bulletin/2022Actpdf/029.pdf\n'
         'Source: https://elaws.gov.bw/PDF/Bulletin/Botswana2024Pdfsi/093.pdf\n'
         'Kind: amendment\n'),
    ]:
        (ROOT / F).write_text(text, encoding='utf-8', newline='\n')
        env = dict(base, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE=date)
        git('add', '--sparse', '--', F, 'tools/constitution/act_29_2022.py', env=env)
        git('-c', 'user.name=Lexifina', '-c', 'user.email=botswana-law@lexifina.com', 'commit', '-q', '-F', '-',
            env=env, inp=msg.encode('utf-8'))
    print('committed:', git('log', '-2', '--format=%h %s').strip().replace('\n', ' | '))
    return 0


if __name__ == '__main__':
    sys.exit(main())
