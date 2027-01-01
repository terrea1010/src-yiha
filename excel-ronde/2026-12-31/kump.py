import json,os,glob
o=[]
for n in range(1,60):
    if os.path.exists(f'p{n}.txt') and os.path.exists(f's{n}.json'):
        s=json.load(open(f's{n}.json'))
        for l in open(f'p{n}.txt'):
            if l.strip(): o.append(s[int(l.split('|')[0])])
for l in open('pb.txt'):
    if l.strip(): o.append(l.split('|')[0])
o=list(dict.fromkeys(o));json.dump(o,open('semua.json','w'));print(len(o))
