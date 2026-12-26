python3 /home/claude/wrt/plans.py; cd /home/claude/town-story-engine
for n in growl slushy next_year; do cp -r /home/claude/wrt/clips/$n/* bounce/clips/$n/; echo "== $n"; python3 make_video.py check $n 2>&1 | grep -v " ok$" | tail -45; done
