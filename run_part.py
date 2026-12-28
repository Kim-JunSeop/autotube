import sys, json, subprocess
i, n = int(sys.argv[1]), int(sys.argv[2]); j = json.load(open("job.json"))
import importlib.util as u
src = open(j["script"]).read(); ns = {}
import re
cuts = eval(re.search(r"^CUTS = (\[.*?\])$", src, re.M).group(1)); W = {k: 1.6 if k in ("B", "B2", "C", "D") else 1. for k, _, _ in cuts}
fr = [f for f in range(round(cuts[-1][2] * 24))]
def w(f):
    for k, a, b in cuts:
        if f / 24 < b - 1e-6: return W[k]
c = [0]
for f in fr: c.append(c[-1] + w(f))
part = [f for f in fr if int(c[f] / c[-1] * n) == i]
if j.get("only"): part = [f for f in part if any(a <= f < b for a, b in j["only"])]
print(part)
if part: subprocess.run([sys.executable, j["script"], str(part), "out", str(j["pct"]), str(j["samples"])], check=True)
