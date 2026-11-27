import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
summary = json.loads((ROOT / "results/summary.json").read_text())
traces = json.loads((ROOT / "traces.json").read_text())["traces"]
decisions = json.loads((ROOT / "results/decisions.json").read_text())
public = {"summary": {"suite": summary["suite"], "monitors": summary["monitors"]},
          "traces": traces, "decisions": decisions}
(ROOT / "website/data.js").write_text("window.BENCH_DATA = " + json.dumps(public, separators=(",", ":")).replace("<", "\\u003c") + ";\n")
print("Built website/data.js from saved evaluation")

web = ROOT / "website"
page = (web / "template.html").read_text().replace("/* STYLE */", (web / "style.css").read_text()).replace("<!-- EDITOR -->", (web / "editor.html").read_text())
(web / "index.html").write_text(page)
dist = web / "dist"
if dist.exists():
    shutil.rmtree(dist)
dist.mkdir()
for name in ["index.html", "app.js", "data.js"]:
    shutil.copy2(web / name, dist / name)
shutil.copytree(web / "fonts", dist / "fonts")
(dist / ".nojekyll").touch()
print("Built allowlisted website/dist; development harnesses excluded")
