"""python up.py <ep> <video> "<YYYY-MM-DD HH:MM KST>"  - puts the file on its own branch and starts upload-files.yml"""
import sys, json, os, shutil, subprocess as sp
BASE = ["pets", "animals", "animal facts", "pet facts", "why do pets", "funny animals", "3d animation", "animated shorts", "critter logic", "science shorts"]
EP = {
 "ep1-dog-spin": dict(title="Why Do Dogs Spin Before They Lie Down? 🌀", description="Dogs spin before they nap, and the bed has a lot to do with it.\n\nIn one test with 62 pet dogs, 19% turned a full circle on a smooth surface. On lumpy shag carpet, 55% did.\n\nSource: Stanley Coren, \"Why Do Dogs Turn in Circles Before Lying Down?\", Psychology Today (2016)\n\n#dogs #animalfacts #pets #shorts", tags=["why do dogs spin before they lie down", "dog facts", "dogs", "dog behavior", "why dogs circle", "puppy", "funny dog"]),
 "ep2-cat-knead": dict(title="Why Do Cats Knead You Like Dough? 🐾", description="Making biscuits probably starts with milk. Then it turns into a real estate deal.\n\nSources: Scientific American, \"Why Do Cats Knead like They're Making Biscuits?\" / Live Science, \"Why do cats knead?\" / The Conversation, \"Why do cats knead?\"\n\n#cats #animalfacts #pets #shorts", tags=["why do cats knead", "cat making biscuits", "cat facts", "cats", "cat behavior", "kitten", "funny cat"]),
 "ep3-dog-tilt": dict(title="Why Do Dogs Tilt Their Heads? 🐶", description="A head tilt may mean your dog knows that word.\n\nIn a study of 40 dogs, the 7 that had learned toy names tilted in 43% of trials. Typical dogs tilted in 2%.\n\nSource: Sommese et al. (2021), \"An exploratory analysis of head-tilting in dogs\", Animal Cognition\n\n#dogs #animalfacts #pets #shorts", tags=["why do dogs tilt their heads", "dog head tilt", "dog facts", "dogs", "smart dogs", "dog behavior", "puppy"])}
ep, vid, when = sys.argv[1:4]; e = EP[ep]; repo = "/home/claude/autotube"; wt = f"/home/claude/pets/up_{ep}"; br = f"upload/critter-{ep}"
R = lambda *a, **k: sp.run(a, check=True, **k)
R("git", "-C", repo, "worktree", "add", "-q", "--detach", wt); R("git", "-C", wt, "checkout", "-q", "--orphan", br); R("git", "-C", wt, "rm", "-rfq", ".")
shutil.copy(vid, f"{wt}/short.mp4")
json.dump([{"file": "short.mp4", "thumb": None, "title": e["title"], "description": e["description"], "tags": e["tags"] + BASE, "category": "15", "channel": "free", "made_for_kids": False, "privacy": "private", "language": "en"}], open(f"{wt}/meta.json", "w"), ensure_ascii=False, indent=1)
R("git", "-C", wt, "add", "-A"); R("git", "-C", wt, "commit", "-qm", f"Critter Logic {ep}"); R("git", "-C", wt, "push", "-q", "origin", br, stderr=sp.DEVNULL)
R("gh", "workflow", "run", "upload-files.yml", "-R", "Kim-JunSeop/autotube", "--ref", "main", "-f", f"branch={br}", "-f", f"publish={when}")
