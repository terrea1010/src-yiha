set -e
python3 rakit_merek.py > rk.txt; head -2 rk.txt
python3 luar.py | head -1
python3 build_merek.py 2027-01-02 "Sabtu 2 Jan" "$(TZ=Asia/Jakarta date '+%-d Jan %H:%M')" /home/user/src-yiha/web
