"""plan: print a job matrix. render: one chunk. Run from the engine folder."""
import json, os, subprocess, sys
sys.path.insert(0, 'bounce/tools')
J = json.load(open('../job/job.json'))
RES, SMP, Q, STEP, CH = J['res'], J['samples'], J['quality'], J.get('step', 1), J['chunk']
import plan_story
def segs(c):
    fps, ss, fo, b = plan_story.load('bounce/clips/' + c)
    only = J.get('only', {}).get(c)
    return [(i, fo(s[1], s[2])[1] - fo(s[1], s[2])[0]) for i, s in enumerate(ss) if only is None or i in only]
if sys.argv[1] == 'plan' and J.get('units'):
    print('matrix=' + json.dumps({'include': [{'id': 'fix%02d' % k, 'work': json.dumps(u)} for k, u in enumerate(J['units'])]}))
elif sys.argv[1] == 'plan':
    units, cur, w = [], [], 0
    for c in J['clips']:
        for i, n in segs(c):
            a = 1
            while a <= n:
                room = max(1, (CH - w)) * STEP
                b = min(n, a + room - 1)
                if n - b < 5 * STEP: b = n
                cur.append([c, i, a, b]); w += (b - a) // STEP + 1; a = b + 1
                if w >= CH: units.append(cur); cur, w = [], 0
    if cur: units.append(cur)
    print('matrix=' + json.dumps({'include': [{'id': k, 'work': json.dumps(u)} for k, u in enumerate(units)]}))
else:
    for c, i, a, b, *st in json.loads(os.environ['WORK']):
        d = 'bounce/clips/%s' % c
        out = '%s/segs/%d' % (d, i)
        subprocess.run([sys.executable, 'bounce/run.py', d + '/story.py', '--fps', '24', '--curves', '--out', out], check=True, env=dict(os.environ, SEG=str(i)))
        os.makedirs(out + '/frames', exist_ok=True)
        cmd = [os.environ['BLENDER'], '-b', '--python', 'bounce/render/blender_render.py', '--', out + '/bake.json', out + '/frames', '--res', RES, '--samples', str(SMP), '--quality', Q, '--blur', '0', '--dof', '0', '--frames', '%d-%d' % (a, b), '--step', str(st[0] if st else STEP)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if 'RENDERED' not in r.stdout: print(r.stdout[-3000:], r.stderr[-3000:]); sys.exit(1)
        print(c, i, a, b, 'ok', flush=True)
