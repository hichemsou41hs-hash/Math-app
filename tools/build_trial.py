"""Trial version for the teacher (2026-12-16: «ارسل لي نسخة تجريبية في كل مرحلة»): python3 tools/build_trial.py OUT_DIR
Writes a static site (the app in the browser with stlite + a start page: free view / full view / trial code) for the separate
repo Math-app-tajriba. Its activation secret is for the trial ONLY (it is visible in the page): never put the real one here.
Run tools/build_offline.py first (file list)."""
import json, os, re, shutil, sys, time, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1])
SECRET = "trial-version-only"
t = open(os.path.join(ROOT, 'offline', 'index.html'), encoding='utf-8').read()
files = re.findall(r'"url": "\.\./([^"]+)"', t)
for d in ('files', 'app'):
    shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
for f in files:
    dst = os.path.join(OUT, 'files', f)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(os.path.join(ROOT, f), dst)
# the trial keeps its number and code apart from the real app (same github.io address = same storage)
g = os.path.join(OUT, 'files', 'gate', 'index.html')
s = open(g, encoding='utf-8').read()
assert 'graphical.act' in s
open(g, 'w', encoding='utf-8', newline='\n').write(s.replace('graphical.act', 'graphical.trial'))
a, b = t.index('// this version runs in the browser and cannot check'), t.index('{ const l = document.createElement("link")')
t = t[:a] + t[b:]
ver = time.strftime('%Y%m%d%H%M')
# one zip instead of hundreds of requests: a single failed request stops the start of stlite
names = sorted(files)
with zipfile.ZipFile(os.path.join(OUT, 'app.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in names:
        z.write(os.path.join(OUT, 'files', f), f)
shutil.rmtree(os.path.join(OUT, 'files'))
i = t.index('  files: {'); j = t.index('\n', i)
t = (t[:i] + '  files: {"app.py": {data: ' + json.dumps(open(os.path.join(ROOT, 'app.py'), encoding='utf-8').read()).replace('</', '<\\/')
     + '}, ".streamlit/secrets.toml": {data: ' + json.dumps(f'ACTIVATION_SECRET = "{SECRET}"\nACTIVATION_OLD_NUMBERS = "always"') + '}},\n'
     + f'  archives: [{{url: new URL("../app.zip?v={ver}", location.href).href, format: "zip"}}],' + t[j:])
t = t.replace('<meta charset="utf-8" />', '<meta charset="utf-8" />\n<meta name="robots" content="noindex,nofollow" />', 1)
os.makedirs(os.path.join(OUT, 'app'), exist_ok=True)
open(os.path.join(OUT, 'app', 'index.html'), 'w', encoding='utf-8', newline='\n').write(t)
p = open(os.path.join(ROOT, 'tools', 'trial_index.tpl.html'), encoding='utf-8').read()
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(p.replace('__SECRET__', SECRET).replace('__VER__', ver))
open(os.path.join(OUT, '.nojekyll'), 'w').close()
shutil.copyfile(os.path.join(ROOT, 'icon-192.png'), os.path.join(OUT, 'icon-192.png'))
print(len(files), 'files ->', OUT)
