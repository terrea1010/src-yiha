A=2027-01-01T15:45+09:00;Z=2027-01-02T02:00+09:00
for x in 1 2 3 4; do [ -f t$x.json ] || echo '{"R":{},"err":[],"i":0}' > t$x.json; python3 tarik.py k$x.txt t$x.json $A $Z >> t$x.log 2>&1; done
