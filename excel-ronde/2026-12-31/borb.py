import json,re,os,sys
sd=set(json.load(open('bor_sudah.json'))) if os.path.exists('bor_sudah.json') else set()
J=r'宝飾時計|処分品|AB-\d{4}|オーリング|ショッパー|カレンダー ?\d|紙袋|ギャランティ|付属品|文字盤.*パーツ|ドラえもん|アクセサリーウォッチ|アソートセット|O-RING|冊子|余りコマ|クラスプ|EPSON|歯車|TIMEX（|取扱説明|アニメ|不動/ジャンク/まとめ売り20本|ヴィヴィアン　コーチ|いろいろまとめて|ZHUFENG|修理部品|パウ・パト|イミテーション'
o=[]
for x in json.load(open('bo.json')):
    if x[0] in sd or re.search(J,x[1]): continue
    o.append(x[0])
json.dump(o,open(sys.argv[1],'w'));json.dump(sorted(sd|set(o)),open('bor_sudah.json','w'));print(len(o))
