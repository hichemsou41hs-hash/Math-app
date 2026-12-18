import glob,os
from PIL import Image
O='../Math-app/icons'; os.makedirs(O,exist_ok=True)
def load(f,size):
    a=Image.open(f).convert('RGBA').resize(size,Image.LANCZOS)
    r,g,b,al=a.split(); al=al.point(lambda v:max(0,int((v-20)*255/235)))
    return Image.merge('RGBA',(r,g,b,al))
for n in ('primitives','proba','arith','complexes','espace'):
    load(f'f/{n}.png',(176,176)).save(f'{O}/{n}.webp',quality=86,method=6)
F=[load(f,(216,137)) for f in sorted(glob.glob('f/suites_*.png'))]
seq=[(F[0],1500)]+[(f,42) for f in F[1:-1]]+[(F[-1],1500)]+[(f,42) for f in F[-2:0:-2]]
seq[0][0].save(f'{O}/suites.webp',save_all=True,append_images=[s[0] for s in seq[1:]],duration=[s[1] for s in seq],loop=0,quality=62,alpha_quality=55,method=6)
F[13].save(f'{O}/suites_still.webp',quality=86,method=6)
for f in os.listdir(O): print(f,os.path.getsize(f'{O}/{f}'))
im=Image.new('RGB',(760,400),'#1b334d'); x=10
for k,f in enumerate((F[0],F[6],F[12])): im.paste(f,(k*250,8),f)
for k,n in enumerate(('primitives','proba','arith','complexes')): a=Image.open(f'{O}/{n}.webp').convert('RGBA'); im.paste(a,(k*185+8,200),a)
im.save('final.png')
