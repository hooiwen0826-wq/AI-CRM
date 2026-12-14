"""저장소의 PDF 리포트를 모아 GitHub Pages용 _site 디렉터리를 만든다.

- 저장소에 커밋된 모든 *.pdf 를 _site 로 복사
- 파일명에 YYYY-MM-DD 가 있으면 그 날짜, 없으면 마지막 커밋 날짜를 사용
- reports.json 을 만들어 index.html 이 목록을 그리게 한다
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)

files = subprocess.check_output(["git", "ls-files", "-z", "*.pdf", "*.PDF"]).decode().split("\0")
files = [f for f in files if f]

reports = []
for f in files:
    stem = Path(f).stem
    m = re.search(r"(\d{4}-\d{2}-\d{2})", stem)
    if m:
        date = m.group(1)
        title = (stem[: m.start()] + stem[m.end():]).strip(" -_") or stem
    else:
        date = subprocess.check_output(
            ["git", "log", "-1", "--format=%cs", "--", f]
        ).decode().strip()
        title = stem
    dest = out / f
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, dest)
    reports.append({
        "title": title,
        "date": date,
        "path": f,
        "size": dest.stat().st_size,
    })

reports.sort(key=lambda r: (r["date"], r["title"]), reverse=True)
(out / "reports.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
shutil.copy2("index.html", out / "index.html")
(out / ".nojekyll").touch()
print(f"{len(reports)} report(s) -> {out}/")
