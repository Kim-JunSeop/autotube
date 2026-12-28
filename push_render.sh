set -e
cd /home/claude/pets/wt_render; mkdir -p .github/workflows font; cp ../render.yml .github/workflows/; cp ../{pet,spin,cast,common,knead,tilt,run_part}.py ../job.json .; cp ../font/baloo-2-latin-800-normal.ttf font/; git add -A; git commit -qm "render $1" --allow-empty; git push -q origin pets3d/render 2>/dev/null; git log -1 --format=%h
