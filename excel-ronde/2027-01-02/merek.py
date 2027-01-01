"""Cocokkan judul/kategori listing ke 25 merek. Tanpa aturan selera; yang dibuang cuma yang jelas bukan jam tangan."""
import re,unicodedata
M=[('Baume & Mercier',r'ボーム ?[&・]? ?(?:アンド)? ?メルシ|(?<![A-Z])BAUME(?![A-Z])'),('Oris',r'(?<![ァ-ヴー])オリス(?![ァ-ヴー])|(?<![A-Z])ORIS(?![A-Z])'),
('TAG Heuer',r'タグ ?・? ?ホイヤ|ホイヤー|HEUER'),('Omega',r'オメガ|OMEGA'),('Maurice Lacroix',r'モーリス ?・? ?ラクロ|LACROIX'),
('Hamilton',r'ハミルトン|HAMILTON'),('Tissot',r'(?<![ァ-ヴー])ティソ|チソット|TISSOT'),('Movado',r'モバー?ド|モヴァード|MOVADO'),
('Bulova',r'ブローバ|ブロバ|BULOVA|アキュトロン|ACCUTRON'),('Bucherer',r'ブヘラ|ブッフェラ|ブッヘラ|BUCHERER'),('Marathon',r'マラソン|MARATHON'),
('Yema',r'(?<![ァ-ヴー])イエマ(?![ァ-ヴー])|(?<![A-Z])YEMA(?![A-Z])'),('Rado',r'(?<![ァ-ヴー])ラドー?(?![ァ-ヴー])|(?<![A-Z])RADO(?![A-Z])'),('Mido',r'(?<![ァ-ヴー])ミドー(?![ァ-ヴー])|(?<![A-Z])MIDO(?![A-Z])'),
('Raymond Weil',r'レイモンド ?・? ?ウ[ェエィ]イ?ル|RAYMOND ?WEIL'),('Eterna',r'エテルナ|(?<![A-Z])ETERNA'),('Longines',r'ロンジン|LONGINES?(?![A-Z])'),
('Zodiac',r'ゾディアック|(?<![A-Z])ZODIAC(?![A-Z])'),('Vulcain',r'[ヴバ]ルカン(?![ァ-ヴー])|VULCAIN'),('Corum',r'(?<![ァ-ヴー])コルム(?![ァ-ヴー])|(?<![A-Z])CORUM(?![A-Z])'),
('Revue Thommen',r'レ[ビヴ]ュー? ?・? ?トー?メン|THOMMEN|(?<![A-Z])REVUE(?![A-Z])|レビュースポーツ'),('Frederique Constant',r'フレデリック ?・? ?コンスタ|FR[EÉ]D[EÉ]RIQUE|コンスタント'),
('Milus',r'(?<![ァ-ヴー])ミルス(?![ァ-ヴー])|(?<![A-Z])MILUS(?![A-Z])'),('Eska',r'(?<![ァ-ヴー])エスカ(?![ァ-ヴー])|(?<![A-Z])ESKA(?![A-Z])'),('Juvenia',r'ジュ[ベヴべバ]ェ?ニア|JUVENIA')]
NAMA=[m for m,_ in M]
norm=lambda t:unicodedata.normalize('NFKC',t).upper()
def merek(judul,kat=''):
    n=norm(judul);h=[m for m,p in M if re.search(p,n)]
    if not h and 'ブランド腕時計' in kat:
        k=norm(kat.split('>')[-1]) if False else norm(kat); h=[m for m,p in M if re.search(p,k)]
    if 'Marathon' in h and re.search('CASIO|カシオ|TIMEX|タイメックス|SEIKO|セイコー|CITIZEN|シチズン|大会|横浜|東京|SHOCK',n): h.remove('Marathon')
    return h
