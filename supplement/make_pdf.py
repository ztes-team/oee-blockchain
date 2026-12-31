"""Typesets the companion (or another Word document of the team) as PDF.

    python supplement/make_pdf.py supplement/Companion.docx supplement/Companion.pdf "running head"

Requires pandoc, XeLaTeX and the TeX Gyre Pagella fonts (text and mathematics). The text comes from the Word file;
this script only chooses the page layout and maps mathematical characters to LaTeX.
"""
import re, subprocess, sys, tempfile, shutil
from pathlib import Path
src, out, head = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]
W = Path(tempfile.mkdtemp()); T = 'c.tex'
SUB = dict(zip('₀₁₂₃₄₅₆₇₈₉ₛₖₙₘᵢⱼₕ', '0123456789sknmijh')); SUP = dict(zip('⁰¹²³⁴⁵⁶⁷⁸⁹ᵖ', '0123456789p'))
MATH = {'ℋ':r'\mathscr{H}','ℰ':r'\mathscr{E}','ℬ':r'\mathscr{B}','𝒜':r'\mathscr{A}','𝒟':r'\mathscr{D}','ℓ':r'\ell','∈':r'\in','∉':r'\notin','∪':r'\cup','∩':r'\cap','∖':r'\setminus','⊆':r'\subseteq','∅':r'\varnothing','⊥':r'\bot','∨':r'\lor','∧':r'\land','¬':r'\lnot','≤':r'\le','≥':r'\ge','≠':r'\ne','⇔':r'\Leftrightarrow','△':r'\triangle','∣':r'\mid','→':r'\to','≺':r'\prec','∞':r'\infty','□':r'\square','∀':r'\forall','∃':r'\exists','⌀':r'\varnothing','∘':r'\circ','⋯':r'\cdots','⋅':r'\cdot','↦':r'\mapsto','↑':r'\uparrow','↓':r'\downarrow','✓':r'\checkmark','⁺':'^{+}','⁻':'^{-}'}
pre = r'''\usepackage{graphicx,newunicodechar,fancyhdr,etoolbox,needspace,titlesec,caption,microtype}
\setmonofont{DejaVu Sans Mono}[Scale=0.8]
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}\fancyhead[R]{\footnotesize\color{gray}HEAD}\fancyfoot[C]{\footnotesize\thepage}
\setlength{\headheight}{14pt}\setlength{\emergencystretch}{3em}\setlength{\parskip}{4pt plus 1pt}\allowdisplaybreaks
\titleformat*{\section}{\large\bfseries}\titleformat*{\subsection}{\normalsize\itshape}
\AtBeginEnvironment{longtable}{\footnotesize\renewcommand{\arraystretch}{1.12}}
'''.replace('HEAD', head)
for c, d in SUB.items(): pre += f'\\newunicodechar{{{c}}}{{\\ensuremath{{_{{{d}}}}}}}\n'
for c, d in SUP.items(): pre += f'\\newunicodechar{{{c}}}{{\\ensuremath{{^{{{d}}}}}}}\n'
for c, d in MATH.items(): pre += f'\\newunicodechar{{{c}}}{{\\ensuremath{{{d}}}}}\n'
pre += r'\newunicodechar{Ā}{\ifmmode\bar{A}\else\=A\fi}'
(W/'pre.tex').write_text(pre)
subprocess.run(['pandoc', str(src), '-t', 'latex', '--standalone', '--extract-media', 'media', '-H', 'pre.tex', '-V', 'documentclass=article', '-V', 'fontsize=10pt', '-V', 'papersize=a4',
  '-V', 'geometry:margin=24mm', '-V', 'mainfont=TeX Gyre Pagella', '-V', 'mathfont=TeX Gyre Pagella Math', '-V', 'colorlinks', '-V', 'linkcolor=black', '-V', 'urlcolor=blue', '-o', T], cwd=W, check=True, capture_output=True)
t = (W/T).read_text()
body = t.index('\\begin{document}')
fix = t[body:]
def height(caption, table):
    """The height of a caption and its table in lines of the text, estimated from the lengths of the cells"""
    plain = lambda x: re.sub(r'\\[a-zA-Z]+|[{}$\\()]', '', x).strip()
    parts = [float(x) for x in re.findall(r'\\real\{([\d.]+)\}', table.split('\\toprule')[0])]
    need = 5 + len(plain(caption)) / 80
    for row in table.split('\\endlastfoot')[-1].split(' \\\\\n')[:-1]:
        cells = [plain(c) for c in row.split(' & ')]
        need += 0.3 + 0.8 * max(1 + len(c) // int(118 * w) for c, w in zip(cells, parts or [1 / len(cells)] * len(cells)))
    return round(need)
ps = fix.split('\n\n'); caps = 0
for i, p in enumerate(ps):
    if re.fullmatch(r'\\\((?:(?!\\\)).)*\\\)[.,]?', p.strip(), flags=re.S): ps[i] = '\\[' + p.strip().replace('\\(', '').replace('\\)', '') + '\\]'     # a formula on its own line
    if re.match(r'\\textbf\{Table S?\d+[A-Z]?\.', p.strip()):     # the caption stays with its table, and a short table stays on one page
        table = ''.join(ps[i+1:i+3]); rows = table.count(' \\\\\n'); words = len(re.sub(r'\\[a-zA-Z]+|[\W_]+', ' ', table).split())
        whole = rows <= 10 and words < 260 or 10 < rows <= 14 and words < 500
        ps[i] = '\\Needspace{%d\\baselineskip}\n' % (height(p, table) if whole else 14) + p; caps += 1
fix = '\n\n'.join(ps)
fix = fix.replace('⁻¹', r'\ensuremath{^{-1}}')
fix = re.sub(r'\\includegraphics\[[^\]]*\]', r'\\noindent\\includegraphics[width=\\linewidth]', fix)
fix = re.sub(r'(\\noindent\\includegraphics\[[^\]]*\]\{[^}]*\})\n\n(\\textbf\{Figure .*?)(?=\n\n)', r'\\noindent\\begin{minipage}{\\linewidth}\1\\par\\smallskip \2\\end{minipage}\\par\\medskip', fix, flags=re.S)
fix = re.sub(r'\\begin\{longtable\}.*?\\end\{longtable\}', lambda m: re.sub(r' \\\\\n(?!\\)', r' \\\\\\addlinespace[2.5pt]\n', m.group()), fix, flags=re.S)     # rows of several lines stay apart
fix = re.sub(r'\\textbf\{(Event Order and the Cost of Auditing Decisions under Evolving\s+Rules)\}', r'{\\LARGE\\bfseries \1\\par}\\medskip', fix, count=1)
t = t[:body] + fix
(W/T).write_text(t)
for _ in range(3): r = subprocess.run(['xelatex', '-interaction=nonstopmode', T], cwd=W, capture_output=True, text=True, errors='replace', timeout=150)
log = (W/'c.log').read_text(errors='replace')
miss = sorted(set(re.findall(r'Missing character: There is no (\S+)', log)))
print('errors', len(re.findall(r'(?m)^!', log)), re.findall(r'(?m)^!.*', log)[:6], '| missing', miss, '| overfull > 15pt', [m for m in re.findall(r'Overfull \\hbox \(([\d.]+)pt[^\n]*lines? ([\d-]+)', log) if float(m[0]) > 15][:20])
shutil.copy(W/'c.pdf', out); shutil.rmtree(W); print(out, subprocess.run(['pdfinfo', str(out)], capture_output=True, text=True).stdout.split('Pages:')[1].split()[0], 'pages')
