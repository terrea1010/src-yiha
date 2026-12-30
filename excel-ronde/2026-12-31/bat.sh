# bat.sh N : batch satuan baru
bash alur.sh
python3 - $1 <<'P'
import json,sys
L=json.load(open('sp.json'));json.dump(L,open(f's{sys.argv[1]}.json','w'));S=json.load(open('sat_sudah.json'));json.dump(S+L,open('sat_sudah.json','w'));print('baru',len(L))
P
timeout 100 python3 sheet.py s$1.json S$1_ 7 6 220
python3 -I tb.py s$1.json 0 999 52 > s$1.txt
