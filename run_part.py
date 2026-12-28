import sys, json, subprocess, re
i, n = int(sys.argv[1]), int(sys.argv[2]); j = json.load(open("job.json")); HEAVY = {"B", "B2", "C", "D"}; items = []
for ep in j["eps"]:
    cuts = eval(re.search(r"^CUTS = (\[.*?\])$", open(ep["script"]).read(), re.M).group(1))
    for f in range(round(cuts[-1][2] * 24)):
        k = next((c[0] for c in cuts if f / 24 < c[2] - 1e-6), cuts[-1][0])
        if ep.get("only") and not any(a <= f < b for a, b in ep["only"]): continue
        items.append((ep, f, ep.get("w", {}).get(k, 1.)))
c = [0]
for x in items: c.append(c[-1] + x[2])
for ep in j["eps"]:
    p = [f for q, (e, f, _) in enumerate(items) if e is ep and int(c[q] / c[-1] * n) == i]
    if p: print(ep["name"], p, flush=True); subprocess.run([sys.executable, ep["script"], str(p), "out", str(j["pct"]), str(j["samples"]), ep["name"] + "_"], check=True)
