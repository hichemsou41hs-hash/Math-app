"""Offline build of the app (teacher 2026-12-08: «يشتغل دون أنترنيت»): writes offline/index.html + offline/sw.js.
The same Python files run in the phone's browser with stlite (Pyodide); the service worker keeps Python, the maths
libraries and the app files after the first visit, so the app then works without internet.
Run after any change of the file list (new library previews, Bac images): python3 tools/build_offline.py"""
import json, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STLITE = "1.12.3"
files = ['app.py', 'mathguard.py', 'typed.py', 'realcalc.py', 'family.py', 'limsteps.py', 'phonekey.py', 'numerics.py', 'offline.py', 'trial.py', 'shell.py', 'activation.py', 'downloads.py', 'bac.py', 'extras.py', 'library.py', 'lessons.py', 'lessonui.py', 'suites.py', 'suites_engine.py', 'suites_chain.py', 'suites_pair.py', 'suites_text.py', 'disc_live.html', 'lessontext.py', 'lessonfig.py', 'suites_plot.html', 'integ.py', 'integ_engine.py', 'integ_prim.py', 'integ_tex.py', 'integ_text.py', 'integ_plot.html', 'icons.py', 'proba.py', 'proba_engine.py', 'proba_words.py', 'proba_draw.py', 'proba_text.py', 'arith.py', 'arith_num.py', 'arith_draw.py', 'arith_engine.py', 'arith_more.py', 'cplx.py', 'cplx_num.py', 'cplx_draw.py', 'cplx_engine.py', 'cplx_eq.py', 'cplx_geo.py', 'cplx_trans.py', 'space.py', 'space_num.py', 'space_engine.py', 'space_pos.py', 'space_set.py', 'space_draw.py', 'lessonpdf.py', 'lessonexport.py', 'latex_omml.py', 'mathinput_convert.py', 'pro_theme.css', 'teacher.jpg',
         'mathinput/index.html', 'mathinput/mathlive.min.js', 'gate/index.html', 'fonts/Amiri-Regular.ttf', 'fonts/Amiri-Bold.ttf', 'fonts/DejaVuSans.ttf', 'fonts/Tajawal-Bold.ttf', 'fonts/Tajawal-ExtraBold.ttf']
for d in ('library', 'bac_dawal', 'icons'):
    for r, _, fs in os.walk(os.path.join(ROOT, d)):
        files += sorted(os.path.relpath(os.path.join(r, f), ROOT).replace(os.sep, '/') for f in fs)
fmap = {f: {'url': '../' + f} for f in files}
CDN = f"https://cdn.jsdelivr.net/npm/@stlite/browser@{STLITE}/build/"
html = open(os.path.join(ROOT, 'tools', 'offline_index.tpl.html'), encoding='utf-8').read()
html = html.replace('__CDN__', CDN).replace('__FILES__', json.dumps(fmap, ensure_ascii=False))
os.makedirs(os.path.join(ROOT, 'offline'), exist_ok=True)
open(os.path.join(ROOT, 'offline', 'index.html'), 'w', encoding='utf-8').write(html)
sw = open(os.path.join(ROOT, 'tools', 'offline_sw.tpl.js'), encoding='utf-8').read()
open(os.path.join(ROOT, 'offline', 'sw.js'), 'w', encoding='utf-8').write(sw.replace('__CDN__', CDN).replace('__VER__', time.strftime('%Y%m%d%H%M')))
print(len(files), 'files ->', os.path.join(ROOT, 'offline'))
