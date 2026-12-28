import json,sys,urllib.parse
for a in sys.argv[1:]:
    i,_,k=a.partition('.')
    u=json.load(open(f'det/{i}.json'))['img'][int(k or 0)]['image']
    print(a,'https://lens.google.com/uploadbyurl?url='+urllib.parse.quote(u,safe=''))
