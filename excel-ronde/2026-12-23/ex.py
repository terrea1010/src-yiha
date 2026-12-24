import json,glob,io,re,datetime
from PIL import Image
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.drawing.image import Image as XI
T='/tmp/claude-tool-results/25ea532d-b421-58ed-ba2e-3fc90150078a/'
t=json.load(open(glob.glob(T+'*dujrboocxabk*')[0]))[0]['text'];d,_=json.JSONDecoder().raw_decode(t)
if isinstance(d,str):d=json.loads(d)
D=d['d'];H=json.load(open('hist.json'));OLD={x['id'] for x in json.load(open('data.json'))}
S=[T+'mcp-remote-devices-blob-'+x+'.jpg' for x in ['1797958889316-w8bav3-bbd4d210','1797958889316-igcimu-2625e951','1797958889316-m550nx-dc189d38','1797958903164-63wdkc-1cd4c595','1797958903165-v8bluv-8c83fc85','1797958903165-9ob549-d98be33d']]
im=[Image.open(p).convert('RGB') for p in S]
L={385:'2 Seiko Type II 7546 pria, dial bersih',208:'10 Seiko: Chronos dan Silver Wave di judul, ada manual gold, sebagian ladies',315:'2 Citizen pria bracelet (Exceed di judul), mati',337:'9 pcs, judul sebut Hamilton, Rado, Gucci, Fendi; ada kotaknya',401:'55 pcs 2,7 kg, judul sebut Nivada dan Seiko Type II, ada manual dan auto',138:'Campur, judul sebut Longines Conquest auto; ada G-Shock'}
DROP={59,69,77,165,286,252,322,309,348,56,195,228,54}
N={6:'5 kepala Seiko lama, 2 digital + 3 analog',14:'5 dress, ada Seiko dan Club La Mer, 2 kecil',15:'3 pcs, Cyma dan Reguno di judul',33:'Dress gold pria, merek luar campur, sebagian bahan',47:'Bracelet pria, ada dial merah dan biru, 1 ladies',63:'4 Citizen, 2 kotak gold',66:'10 kepala campur, Seiko/Ricoh/Orient',68:'10 kepala, beberapa kotak, campur fashion',73:'Campur Seiko-an, ada kotak dan bracelet',102:'5 Citizen, ada manual, sebagian ladies',105:'5 pcs, ada diver merah biru',109:'35 Citizen semua, banyak ladies',113:'Orient Carina + Rado manual, sebagian ladies',119:'4 Citizen Reguno/manual',125:'23 Seiko gold plated, banyak ladies',134:'62 pcs, judul sebut Rado dan Lancel',135:'20 pcs Alba/Vega, fashion lama',140:'Citizen semua, banyak gold plated, ada auto dan manual',155:'4 bracelet pria, judul sebut Dolce dan Orient chrono',156:'3 Seiko Lucent pria, 1 masih ada tag',159:'5 pcs, judul sebut Presage dan Exceed, beberapa ada tag',160:'18 Seiko/Alba, sebagian ladies',162:'7 Citizen Eco-Drive pria',164:'5 Seiko Spirit kotak, rapi',167:'26 pcs, Seiko dan Elgin di judul',168:'6 pcs, Seiko dan Moeris di judul, sebagian ladies',185:'4 Citizen Cosmotron pria',200:'2 Seiko 9539 tipis pria',201:'10 pcs campur, merek nggak ditulis',205:'12 pcs campur, merek nggak ditulis',207:'6 chrono modern, judul sebut Tissot dan Seiko Wired',209:'224 pcs, judul sebut Rado dan Burberry',218:'±54 Citizen/Casio',222:'20 bracelet, Citizen/Seiko, sebagian ladies',225:'49 Seiko semua, ada Seiko 5',226:'2 Citizen Deluxe Junior manual, bulat gold',261:'1 kg, judul sebut Tissot dan Seiko',263:'±12 pcs, Seiko/Citizen',275:'12 manual, judul sebut Takano Chateau Nobel, banyak ladies',294:'100 kepala, mayoritas pria vintage, semua kelihatan di foto',298:'3 Citizen Crystron pria',318:'2 Citizen day-date pria, bracelet',323:'3 small-second/militer antik, ada Moeris, kemungkinan kecil',324:'42 pcs, judul sebut Rado, campur fashion',332:'Seiko/Citizen banyak yang masih ada tag (Exceline, Lucent), banyak ladies',333:'2 kepala manual Cathay, silver + dial kuning',341:'2 manual antik Swiss, dial tua',347:'2 Buler Swiss manual jalan, satu dial kompas unik',360:'23 pcs, Casio/Seiko/Citizen',361:'±10 kg, judul sebut Rado',384:'3 Seiko, 1 kotak 17 jewels',389:'13 Seiko, judul sebut Dolce, Exceline, Chronos',404:'Seiko campur + box, 21 bid',405:'11 Seiko/Alba dari toko tutup + 3 dial',414:'20 Seiko/Alba, ada moonphase',417:'11 Seiko/Citizen, judul sebut Cyma',419:'8 pcs Seiko/Casio/Alba',422:'18 pcs, Orient, Technos, Buren',423:'20 pcs pria, Citizen Exceed dan Ricoh',425:'12 Seiko auto, sebagian ladies'}
rows=[]
for j,x in enumerate(D):
    i,ix,pr,bid,end,st,ti,fx,start,n=x
    if ix in DROP: continue
    assert i not in OLD
    k,q=divmod(j,24);a=round(q%6*1024/6);b=q//6*192
    ph=im[k].crop((a,b,a+168,b+190))
    kg=re.search(r'(\d+(?:\.\d+)?)\s*(?:kg|キロ)',ti,re.I);kg=float(kg.group(1)) if kg else 0
    note={123:'6,2 kg campur, merek macam-macam',95:'94 pcs 3,5 kg campur, merek nggak ditulis',118:'10 pcs campur, judul sebut Seiko',387:'30 pcs campur, judul sebut Casio',400:'49 pcs campur Seiko/Citizen/Alba, sebagian ladies'}.get(ix) or N.get(ix) or L.get(ix) or ((f'{n} pcs' if n>=5 else (f'{kg:g} kg' if kg else 'Tumpukan'))+' campur, judul sebut Seiko/Citizen/Casio, kemungkinan ada ladies')
    big=kg>=2 and ix not in L
    if big: note+='; gambling, cuma lapisan atas yang kelihatan'
    pp=pr/n if n else 0
    if n and pr>=1000: note+=f'; ±¥{pp:,.0f}/jam'.replace(',','.')
    if bid==0 and pp>1500: note+=' → WL, open ketinggian'
    if fx: note+='; harga tetap'
    h=H.get(i)
    if h: note+=' | relist: dulu '+h[0]+(f' ("{h[1]}")' if h[1] else '')
    if start>'2026-12-22T21:25': note+=' | dipasang atau relist malam ini'
    rows.append(['LOLOS' if ix in L else 'MUNGKIN','まとめ kiloan' if big else 'まとめ',i,pr,bid,end,st,note,ti,ph,ix])
rows.sort(key=lambda r:(r[0],r[1]!='まとめ',r[5]))
wb=openpyxl.Workbook();ws=wb.active;ws.title='Borongan tambahan'
ws.append(["Verdict","Feedback","Foto","Tutup (WIB)","Hari","Kategori","Link","Harga (¥)","Bid","Seller","Catatan","Judul"])
for r in rows:
    w=datetime.datetime.fromisoformat(r[5][:19])-datetime.timedelta(hours=2);assert w.date()==datetime.date(2026,12,23)
    u='https://auctions.yahoo.co.jp/jp/auction/'+r[2]
    ws.append([r[0],None,None,w.strftime('%d Des %H:%M'),'Rab',r[1],u,r[3],r[4],'Store' if r[6] else 'Individu',r[7],r[8]])
    m=ws.max_row;ws.row_dimensions[m].height=145
    for c in ws[m]:c.alignment=Alignment(vertical='center',wrap_text=True)
    ws.cell(m,1).fill=PatternFill('solid',fgColor='D9EAD3' if r[0]=='LOLOS' else 'FCE5CD')
    ws.cell(m,7).hyperlink=u;ws.cell(m,7).font=Font(color='1155CC',underline='single');ws.cell(m,8).number_format='#,##0'
    b=io.BytesIO();r[9].save(b,'JPEG',quality=90);b.seek(0);ws.add_image(XI(b),f'C{m}')
for c in ws[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='434343')
for i,x in enumerate([13,24,24,13,6,14,30,10,6,10,46,50]):ws.column_dimensions['ABCDEFGHIJKL'[i]].width=x
ws.freeze_panes='D2';ws.auto_filter.ref=ws.dimensions
wb.save('Borongan Tambahan Rabu 23 Des.xlsx')
from collections import Counter
print(len(D),Counter((r[0],r[1]) for r in rows))
for r in rows: print(r[10],r[0][:3],r[2],r[5][11:16],r[3],r[4],r[7],'|',r[8][:55])
ck=Image.new('RGB',(168*8,190*3),'white')
for q,r in enumerate(rows[:24]):ck.paste(r[9],(q%8*168,q//8*190))
ck.save('chk2.jpg')
json.dump([r[2] for r in rows],open('extra_ids.json','w'))
