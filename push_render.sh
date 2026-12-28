set -e
cd /home/claude/pets/wt_render; mkdir -p .github/workflows; cp ../render.yml .github/workflows/; cp ../pet.py ../spin.py ../run_part.py ../job.json .; git add -A; git commit -qm "render $1" --allow-empty; git push -q origin pets3d/render 2>/dev/null; git log -1 --format=%h
