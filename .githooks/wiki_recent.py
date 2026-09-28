"""위키 git 기록에서 최근 생성된 글을 뽑아 Home.md 의 RECENT 구간을 갱신한다."""
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

LIMIT = 5
KST = timezone(timedelta(hours=9))
START, END = "<!-- RECENT:START -->", "<!-- RECENT:END -->"
EXCLUDE = {"Home", "Projects", "Troubleshooting", "Design-Architecture", "Tech-Notes", "Books"}
PREFIX = re.compile(r"^(Tech-[A-Za-z]+|Books|Project|Trouble|Design)-")

wiki = Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def git(*args):
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=wiki, capture_output=True, text=True, check=True,
    ).stdout


def created_at(file):
    # --follow 로 이름 변경 이전까지 추적해 최초 생성 커밋을 찾는다
    # 아직 커밋되지 않은(이번 커밋에 추가되는) 글은 현재 시각으로 본다
    log = git("log", "--follow", "--format=%ct", "--", file).split()
    return int(log[-1]) if log else int(time.time())


def title(page):
    return PREFIX.sub("", page).replace("-", " ")


pages = [
    (Path(f).stem, created_at(f))
    for f in git("ls-files", "*.md").splitlines()
    if "/" not in f and not f.startswith("_") and Path(f).stem not in EXCLUDE
]
recent = sorted(pages, key=lambda p: p[1], reverse=True)[:LIMIT]

# Home 이 가운데 정렬이라 목록 기호 없이 한 줄씩 나열한다
body = "<br>\n".join(
    f"[[{title(p)}|{p}]] <sub>{datetime.fromtimestamp(t, KST):%Y-%m-%d %H:%M}</sub>"
    for p, t in recent
)
home = wiki / "Home.md"
text = home.read_text()
home.write_text(re.sub(f"{START}.*?{END}", f"{START}\n\n{body}\n\n{END}", text, flags=re.S))
print(body)
