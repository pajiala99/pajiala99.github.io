"""Checks the page before it goes live. Run from anywhere: python3 tools/check_site.py [--links]

The page is one hand-written file with no build step, so nothing else would catch a missing picture,
a project the page points to but doesn't have, or a phone number left in the public résumé.
Needs Node (to parse the script) and, for the résumé, pypdf. --links also opens every outside link.
"""
import json
import logging
import re
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
page = (ROOT / "index.html").read_text(encoding="utf-8")
problems = []


def check(ok, message):
    if not ok:
        problems.append(message)


script = page[page.index("<script>\n(() => {") + len("<script>"):page.rindex("</script>")]
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(script)
node = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
Path(f.name).unlink()
check(node.returncode == 0, "the script does not parse: " + node.stderr.strip()[:300])

# files, ids and projects the page refers to
for path in sorted(set(re.findall(r"""['"(](assets/[\w./-]+\.\w+)['")]""", page))):
    check((ROOT / path).is_file(), f"missing file: {path}")
ids = re.findall(r'\bid="([\w-]+)"', page)
static = page[:page.index("<script>\n(() => {")]
static_ids = re.findall(r'\bid="([\w-]+)"', static)
check(len(static_ids) == len(set(static_ids)), "an id is used twice")
for ref in set(re.findall(r"\$\('#([\w-]+)'\)", script)):
    check(ref in ids, f"the script looks for #{ref}, which is not on the page")
projects = re.findall(r"^  \{ id: '(\w+)', title: ", page, re.M)
check(len(projects) == len(set(projects)) and projects, "project ids are missing or repeated")
for ref in set(re.findall(r'data-open="(\w+)"', static)):
    check(ref in projects, f"a button opens '{ref}', which is not a project")
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
said = re.search(r"projects: '(\w+) projects\.", page)
check(said and said.group(1).lower() == WORDS[len(projects)], f"the guide says '{said and said.group(1)} projects'; the page has {len(projects)}")

# the guide: likely questions must get an answer that fits, every project must be known by name, and it must not invent
ASK = {
    "How many projects does he have?": f"{len(projects)} are on this page",
    "Who is Hardik?": "Computer Engineering",
    "Where is he based?": "Patiala",
    "What is he working on now?": "newest",
    "Does he know React?": "use React: SafeTrail",
    "Does he know JavaScript?": "TypeScript/JavaScript",
    "Does he know Docker?": "Dockerfile",
    "Does he know Kubernetes?": "not on his record",
    "Which project uses Kafka?": "E-Commerce",
    "What is Raseed built with?": "PyTorch",
    "Is Parchi deployed on AWS?": "AWS Academy",
    "Can he start in spring 2027?": "looking for",
    "Has he done any internships?": "No industry internship",
    "Why should we hire him?": "first place at BIOS",
    "What was the hardest bug he fixed?": "deleted every row",
    "What is his weakest point?": "No industry internship",
    "What is his phone number?": "Email is the channel",
    "Is he married?": "The record doesn't say",
}


def cut(start, end):
    i = script.index(start)
    return script[i:script.index(end, i) + len(end)]


guide = "const EMAIL = 'a@b.c';" + cut("const PROJECTS = [", "\n];") + cut("const listOf = ", "let sampleFn = null") + """;
const ask = [...JSON.parse(process.argv[1]), ...PROJECTS.map(p => [`What is ${p.title}?`, p.title.split(' ')[0]])];
const wrong = ask.map(([q, want]) => [q, want, answerLocal(q)]).filter(([, want, got]) => !got.toLowerCase().includes(want.toLowerCase()));
console.log(JSON.stringify([...wrong, ...TOOLS.filter(t => !t.on.length).map(t => [t.name, 'a project that lists it', 'nothing'])]));"""
run = subprocess.run(["node", "-e", guide, json.dumps(list(ASK.items()))], capture_output=True, text=True)
check(run.returncode == 0, "the guide does not run: " + run.stderr.strip()[-300:])
for question, want, got in json.loads(run.stdout or "[]"):
    problems.append(f"the guide, asked '{question}', should give '{want}' but gives '{got[:90]}'")

# what search engines and link previews read
for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
    try:
        json.loads(block)
    except ValueError as e:
        problems.append(f"structured data is not valid JSON: {e}")
description = re.search(r'<meta name="description" content="([^"]*)"', page)
check(description and 50 <= len(description.group(1)) <= 220, "the search description is missing or too long")

# house rules
emoji = re.findall("[\U0001F000-\U0001FAFF\u2600-\u26FF\uFE0F]", page)
check(not emoji, f"emoji on the page: {emoji}")
resume = ROOT / "assets" / "Hardik-Pajiala-Resume.pdf"
try:
    from pypdf import PdfReader
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    pdf = PdfReader(resume)
    text = " ".join(p.extract_text() for p in pdf.pages)
    check(len(pdf.pages) == 1, f"the résumé has {len(pdf.pages)} pages")
    check(not re.search(r"(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}", text), "the public résumé shows a phone number")
except ImportError:
    print("note: pypdf is not installed, so the résumé was not read")

if "--links" in sys.argv:
    urls = sorted({u.rstrip("/") for u in re.findall(r"""(?:href="|href: ')(https?://[^"']+)""", page) if "fonts." not in u and "linkedin.com" not in u})   # LinkedIn refuses scripts

    def status(url):
        for _ in range(2):   # a sleeping free server can need a second try
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
                return url, urllib.request.urlopen(req, timeout=60).status
            except Exception as e:
                last = getattr(e, "code", None) or type(e).__name__
        return url, last

    with ThreadPoolExecutor(12) as pool:
        for url, code in pool.map(status, urls):
            check(code == 200, f"{code} {url}")
    print(f"{len(urls)} links opened")

for p in problems:
    print("PROBLEM:", p)
print(f"{len(projects)} projects, {len(problems)} problem{'' if len(problems) == 1 else 's'}")
sys.exit(bool(problems))
