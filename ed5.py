import json
p=r'C:\Users\hicham\.claude\projects\C--Users-hicham-Documents-math-docs\7750718b-2846-49c5-9558-fdcffce4c297.jsonl'
for l in open(p,encoding='utf-8'):
    if 'cat > suites_pair.py' in l and 'W = sp.Symbol' in l:
        for b in json.loads(l)['message']['content']:
            c=b.get('input',{}).get('command','') if isinstance(b,dict) else ''
            if c.count("cat > suites_pair.py <<") and "W = sp.Symbol" in c:
                open('ed5.py','w',encoding='utf-8',newline='\n').write(c.split("py -X utf8 - <<'E'\n",1)[1].split("\nE\n",1)[0]+'\n')
