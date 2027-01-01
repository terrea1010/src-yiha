import json,sys
m={x[0]:x for x in json.load(open('masuk.json'))}
L=json.load(open(sys.argv[1]));a,b=int(sys.argv[2]),int(sys.argv[3])
for k in range(a,min(b,len(L))): x=m[L[k]]; print(k,x[0],x[2],x[3],x[4][8:],x[1][:int(sys.argv[4])])
