"""The documentation can be read from the README: every relative link points to a file that exists
(and to a heading that exists, where it names one), every Markdown document is at most three
clicks from the README, and every command names a program that exists. Documents of test fixtures
and caches are not documentation."""
import re
import subprocess
import sys
import unicodedata
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", ".pytest_cache", "tests", "node_modules", "__pycache__", ".ztes-minimal"}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CODE = re.compile(r"```.*?```", re.S)


def documents():
    return [p for p in ROOT.rglob("*.md") if not SKIP & set(p.relative_to(ROOT).parts)]


def slug(heading):
    """The anchor GitHub gives a heading."""
    h = heading.strip().lower()
    h = "".join(c for c in h if c in " -_" or unicodedata.category(c)[0] in "LN")
    return h.replace(" ", "-")


def anchors(path):
    text = CODE.sub("", path.read_text(encoding="utf8"))
    return ({slug(m.group(1)) for m in re.finditer(r"(?m)^#{1,6}\s+(.*?)\s*$", text)}
            | set(re.findall(r'<a id="([^"]+)"></a>', text)))          # explicit anchors, e.g. the rules


def links(path):
    """(target file, anchor or None) for every relative link of a document."""
    text = CODE.sub("", path.read_text(encoding="utf8"))
    for m in LINK.finditer(text):
        t = m.group(1)
        if t.startswith(("http://", "https://", "mailto:")):
            continue
        target, _, anchor = t.partition("#")
        yield ((path.parent / target).resolve() if target else path, anchor or None)


def test_every_relative_link_resolves():
    broken = []
    for d in documents():
        for target, anchor in links(d):
            if not target.exists():
                broken.append(f"{d.relative_to(ROOT)} -> {target}")
            elif anchor and target.suffix == ".md" and anchor not in anchors(target):
                broken.append(f"{d.relative_to(ROOT)} -> {target.relative_to(ROOT)}#{anchor}")
    assert not broken, "\n".join(broken)


def test_every_document_is_at_most_three_clicks_from_the_readme():
    start = ROOT / "README.md"
    depth = {start: 0}
    queue = deque([start])
    while queue:
        d = queue.popleft()
        for target, _ in links(d):
            if target.is_dir():
                target = next((target / n for n in ("README.md", "DESIGN.md") if (target / n).exists()), target)
            if target.suffix == ".md" and target.exists() and target not in depth:
                depth[target] = depth[d] + 1
                queue.append(target)
    far = [f"{d.relative_to(ROOT)}: {depth.get(d, 'unreachable')}" for d in documents() if depth.get(d, 99) > 3]
    assert not far, "\n".join(far)


def test_every_command_names_a_program_that_exists():
    """Commands start in the root of the repository; the guides of a folder may start in that folder. Archived
    guides name programs of ZTES Minimal, and the changelog keeps earlier names."""
    archived = [ROOT / "checks" / "supplement-v1.25", ROOT / "checks" / "review-v1.25",
                ROOT / "experiments" / "cold-chain" / "probe"]
    missing = []
    for d in documents():
        if d.name in ("CHANGELOG.md", "LEGACY-NUMBERS.md") or d.parent in archived:
            continue
        for program in re.findall(r"python3? (?:-\S+ )*([\w./-]+\.py)", d.read_text(encoding="utf8")):
            if not any((base / program).exists() for base in (ROOT, d.parent)):
                missing.append(f"{d.relative_to(ROOT)}: {program}")
    assert not missing, "\n".join(missing)


def test_the_descriptions_agree_with_the_index_and_the_manuscript():
    """The number of elaborations is stated in three places, and the manuscript in three more."""
    index = (ROOT / "elaborations" / "README.md").read_text(encoding="utf8")
    n = len(re.findall(r"(?m)^\| \d+ \| \[", index))
    words = {18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one", 22: "twenty-two"}
    assert f" {n} elaborations" in " ".join((ROOT / "CITATION.cff").read_text(encoding="utf8").split())
    assert f"{words[n]} elaborations" in (ROOT / ".zenodo.json").read_text(encoding="utf8")
    assert f"{words[n]} numbered elaborations" in (ROOT / "README.md").read_text(encoding="utf8")
    named = {re.search(r"manuscript EN (\d+\.\d+\.\d+)", (ROOT / p).read_text(encoding="utf8")).group(1)
             for p in ("README.md", "PAPER.md", "supplement/README.md")}
    newest = re.search(r"(?m)^## With EN (\S+)", (ROOT / "CHANGELOG.md").read_text(encoding="utf8")).group(1)
    assert named == {newest}


def test_the_checks_refuse_to_run_without_assertions():
    """With python -O a check could not fail, so each program that compares its table must stop instead."""
    programs = sorted((ROOT / "checks" / "examples").glob("*.py"))
    assert len(programs) == 7
    for p in programs:
        r = subprocess.run([sys.executable, "-O", str(p), "--check"], capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode != 0 and "assertions" in r.stderr, p.name
