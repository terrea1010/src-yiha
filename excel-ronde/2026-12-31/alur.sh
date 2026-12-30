python3 -I konv.py && python3 saring_borongan.py masuk.json bo.json > bo.txt
python3 -c "import json;json.dump([x[0] for x in json.load(open('bo.json'))],open('bd.json','w'))"
python3 satuan.py > sp.txt; head -1 bo.txt sp.txt; tail -1 tarik.log
