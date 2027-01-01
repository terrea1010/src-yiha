import json,glob,io,re,datetime,unicodedata,sys
from PIL import Image
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.drawing.image import Image as XI
from collections import Counter
from rows import B,F,TOP
from rows_malam import G
M=json.load(open('meta.json'));H=json.load(open('hist.json'))
T='/tmp/claude-tool-results/eb306aaa-9b63-5f54-a492-2764808f957c/mcp-remote-devices-blob-'
S=[T+x+'.jpg' for x in ('1798107549531-ei0uzv-c50f6d04','1798107549532-350kj9-4d3f2b12','1798107549532-i0bz9k-eb6e08ad','1798107551179-qj734q-e84ac9bd','1798107551179-4kkv9r-84ac2e51','1798107573014-bbxrin-a0d1a58b','1798123445209-5yzuib-6e2041da')]
im=[Image.open(p).convert('RGB') for p in S];assert all(i.size==(1024,768) for i in im)
O=['LOLOS ⭐','LOLOS','MUNGKIN','TOLAK nyaris']
VV={'LS':O[0],'L':O[1],'M':O[2],'K':O[2],'T':O[3]}
TAG=set(['F101','F103','F104','F105','F106','F107','F111','F112','F113','F115','F116','F117','F118','F120','F123','F124','F126','F127','F130','F131','F132'])
rows={'P':[],'B':[],'S':[],'T':[]};rel=0;seen=set()
rp=lambda n:f'{n:,.0f}'.replace(',','.')
for k,(c,i,t,p,b,e,st) in enumerate(M):
    if c=='F120':continue  # dibatalkan seller
    v,note=(B if c[0]=='B' else F if c[0]=='F' else G)[int(c[1:])]
    s='B' if c[0]=='B' or (c[0]=='G' and int(c[1:])<10) else 'T' if c in TAG or c in('G14','G21','G25') else 'S'
    if c[0]=='G':note='BARU. '+note;k=210+int(c[1:])
    n=unicodedata.normalize('NFKC',t).upper()
    kat={'B':'まとめ','S':'Satuan','T':'TAG/chrono'}[s]
    if v=='K':kat='まとめ kiloan';note+='; gambling, cuma lapisan atas yang kelihatan'
    if s=='B' and v!='T' and 'per jam' not in note and '/jam' not in note:
        q=[int(x) for x in re.findall(r'(\d{1,3})\s*(?:本|点|個|PCS)',n)];q=max(q) if q else 0
        g=re.match(r'(\d+) ',note);q=q or (int(g[1]) if g else 0)
        if q>1 and p>=1000:
            pp=p/q;note+=f' ±¥{rp(pp)}/jam'
            if b==0 and pp>1500 and 'WL' not in note:note+=' → WL, open ketinggian'
    if i in H:
        h=H[i];rel+=1;note+=' | relist: dulu '+h[0]+(f' ("{h[1]}")' if h[1] else '')
    q,r=divmod(k,35);x,y=r%7*146,r//7*153
    ph=im[q].crop((x,y,x+144,y+151))
    a=ph.convert('L').point(lambda z:255 if z<225 else 0).getbbox()
    row=[VV[v],kat,i,p,b,e,st,note,t,ph,c]
    assert i not in seen;seen.add(i)
    rows[s].append(row)
    if c in TOP:assert v=='LS',c;rows['P'].append(row)
print('LS bukan TOP',[r[10] for x in 'BST' for r in rows[x] if r[0]==O[0] and r[10] not in TOP],'relist',rel)
wb=openpyxl.Workbook();wb.remove(wb.active)
lo=datetime.datetime(2026,12,25)
for s,nm in(('P','Pilihan terkuat'),('B','Borongan'),('S','Satuan'),('T','TAG & chrono')):
    R=rows[s]
    if s=='P':R.sort(key=lambda r:TOP.index(r[10]))
    else:R.sort(key=lambda r:(O.index(r[0]),'kiloan' in r[1],r[5]))
    ws=wb.create_sheet(nm);ws.append(["Verdict","Feedback","Foto","Tutup (WIB)","Hari","Kategori","Link","Harga (¥)","Bid","Seller","Catatan","Judul"])
    for r in R:
        w=datetime.datetime.fromisoformat(r[5][:16])-datetime.timedelta(hours=2);assert lo<=w<lo+datetime.timedelta(days=1),r
        u='https://auctions.yahoo.co.jp/jp/auction/'+r[2];t=r[8] if r[8][0] not in '=+-@' else ' '+r[8]
        ws.append([r[0],None,None,w.strftime('%d Des %H:%M'),'Jum',r[1],u,r[3],r[4],'Store' if r[6] else 'Individu',r[7],t])
        x=ws.max_row;ws.row_dimensions[x].height=135
        for c in ws[x]:c.alignment=Alignment(vertical='center',wrap_text=True)
        ws.cell(x,1).fill=PatternFill('solid',fgColor='FFE599' if '⭐' in r[0] else {'L':'D9EAD3','M':'FCE5CD','T':'F4CCCC'}[r[0][0]])
        ws.cell(x,7).hyperlink=u;ws.cell(x,7).font=Font(color='1155CC',underline='single');ws.cell(x,8).number_format='#,##0'
        bb=io.BytesIO();r[9].save(bb,'JPEG',quality=90);bb.seek(0);ws.add_image(XI(bb),f'C{x}')
    for c in ws[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='434343')
    for a,x in zip('ABCDEFGHIJKL',[13,24,21,13,6,13,30,10,6,10,56,46]):ws.column_dimensions[a].width=x
    ws.freeze_panes='D2';ws.auto_filter.ref=ws.dimensions
    print(nm,len(R),dict(Counter(r[0] for r in R)))
    for r in R if s=='P' else []:print(r[10],r[5][5:16],r[3],r[4],r[2],r[7][:400])
wb.save('/home/user/w/s/Screening Jumat 25 Des (update malam).xlsx')
from PIL import ImageDraw
A=rows["P"]+[r for x in "BST" for r in rows[x] if r[10] not in TOP][::6]
ck=Image.new("RGB",(144*10,166*5),"white")
d=ImageDraw.Draw(ck)
for q,r in enumerate(A[:50]):
    ck.paste(r[9],(q%10*144,q//10*166+14));d.text((q%10*144+2,q//10*166),r[10]+" "+r[7][:20],fill="black")
ck.save("chk.jpg")
