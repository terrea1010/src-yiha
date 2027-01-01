python3 konv.py; python3 saring_borongan.py masuk.json bo.json > bo.txt; python3 bq.py $1; cut -c1-150 $1.txt; python3 sheet.py $1.json s$1_ 8 5 230; tail -1 t.log
