import json, re, sys

P = '/workspace/toreca-navi/data.json'
W = '/workspace/work-hanatore/20261206/'
d = json.load(open(P))
TODAY = '2026-12-06'
NOW = '2026-12-06T10:52:00+09:00'
DRY = '--apply' not in sys.argv
changes = []
added = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(container, storeId, price, asOf, note, url, cond=None):
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (cond is None or (o.get('cond') or 'sealed') == cond):
            if o['price'] != price:
                changes.append((container.get('name') or container.get('id'), storeId, o.get('cond'), o['price'], price))
            o['price'] = price
            o['asOf'] = asOf
            o['source'] = 'actual'
            if url:
                o['sourceUrl'] = url
            if note is not None:
                o['note'] = note
            return True
    return False


# ================= シンソク 12/06 郵送買取価格一覧（10:36取得） =================
SU = 'https://shinsoku-tcg.com/yuso-kaitori'
SN = 'シンソク 12/06 郵送買取価格一覧 ポケカ（状態S・減額なし／10:36時点）'
shin = {'hadou': 6600, '30th': 17100, 'megabrave': 6000, 'infernox': 13000,
        'terastal': 14600, 'f151': 39000, 'blackbolt': 20000, 'whiteflare': 19000, 'rocket': 19000,
        'heatwave': 16100, 'munikis': 6500, 'ninjaspinner': 5800, 'abysseye': 5900,
        'stormemerald': 6600, 'megasymphonia': 5800, 'megadream': 10200, 'paradise': 14000}
for k, v in shin.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SN, SU)
# 超電ブレイカーは12/06の一覧に掲載なし → 12/03値を据え置き

SUO = 'https://shinsoku-tcg.com/yuso-kaitori/onepiece'
SNO = 'シンソク 12/06 郵送買取価格一覧 ワンピ（状態S・減額なし／10:36時点）'
shinop = {'op18': 6600, 'eb05': 7000, 'op17': 7100, 'op16': 7100, 'eb03': 10600,
          'heroinesprecious': 12500, 'eb04': 11400, 'prb02': 8600, 'prb01': 18100,
          'eb02': 20100, 'eb01': 17600, 'op05': 38100, 'op01': 28700}
for k, v in shinop.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SNO, SUO)

# ================= ラントゥ 12/06（10:44取得・バリエーション別） =================
TU = 'https://runto666.com/product-category/card/'
TN = 'Runto公式HP 買取カート価格（2026-12-06 10:44取得・シュリンク有/無）'
rt = {'hadou': (6600, 6200), '30th': (17000, 16000), 'megabrave': (6700, 6000), 'infernox': (13500, 11000),
      'terastal': (14000, 12000), 'f151': (38000, 30000), 'supervolt': (23000, 18000),
      'paradise': (14000, 12000), 'blackbolt': (20000, 18000), 'whiteflare': (18000, 16000),
      'rocket': (18000, 14000), 'heatwave': (16000, 12000), 'munikis': (6600, 6300),
      'ninjaspinner': (6400, 6200), 'abysseye': (6500, 6200), 'stormemerald': (6800, 6000),
      'megasymphonia': (6000, 5700), 'megadream': (10000, 9000)}
for k, (s, o_) in rt.items():
    note_s = TN
    note_o = TN
    if k == 'f151':
        note_s += '（シュリ有38,000は在庫復活）'
    if k == 'munikis':
        note_o += '（シュリ無6,300は在庫切れ）'
    set_offer(box(k), 'runto', s, TODAY, note_s, TU, 'sealed')
    set_offer(box(k), 'runto', o_, TODAY, note_o, TU, 'opened')
rtop = {'op18': 6500, 'eb05': 7500, 'op17': 7200, 'op16': 7000, 'eb04': 12000, 'eb03': 11000,
        'prb02': 8000, 'prb01': 18000, 'eb02': 20000, 'eb01': 15000, 'op05': 35000, 'op01': 25000}
for k, v in rtop.items():
    set_offer(box(k), 'runto', v, TODAY, TN.replace('シュリンク有/無', 'ワンピBOX'), TU)

# ================= 森森買取 12/06 =================
MU = 'https://www.morimori-kaitori.jp/category/0112001'
MN = '森森買取 本日の買取価格（2026-12-06 更新／未開封BOXカテゴリ）'
mori = {'hadou': 6300, '30th': 16600, 'megabrave': 6000, 'infernox': 12000, 'terastal': 14800,
        'f151': 37500, 'supervolt': 24000, 'blackbolt': 15000, 'whiteflare': 14000, 'rocket': 16000,
        'heatwave': 16600, 'munikis': 7000, 'ninjaspinner': 6500, 'abysseye': 5600,
        'stormemerald': 6500, 'megasymphonia': 6000, 'megadream': 7800}
for k, v in mori.items():
    note = MN
    if k == 'blackbolt':
        note += '（通常BOX。デラックスBOXは21,000）'
    if k == 'whiteflare':
        note += '（通常BOX。デラックスBOXは19,000）'
    set_offer(box(k), 'morimori', v, TODAY, note, MU)
# 楽園ドラゴーナは12/06の一覧に掲載なし → 据え置き
MO = 'https://www.morimori-kaitori.jp/category/2403'
MNO = '森森買取 本日の買取価格（2026-12-06 更新／ワンピースBOX）'
morop = {'op18': 4800, 'eb03': 8500, 'eb04': 12000, 'eb02': 20000, 'eb01': 18500, 'op05': 38000,
         'op01': 30000, 'prb02': 8500}
for k, v in morop.items():
    set_offer(box(k), 'morimori', v, TODAY, MNO, MO)
# op16は掲載なし → 11/30値を据え置き

# ================= トレカバンク 12/06（全4ページ走査・397件） =================
BU = 'https://store.torecabank.com/mail_buy_list'
BT = 'トレカバンク郵送買取リスト（2026-12-06 10:41取得・397件）'
set_offer(box('hadou'), 'torecabank', 6100, TODAY, BT + '／未開封BOX（シュリンク付き）残り317点', BU)
set_offer(box('prb01'), 'torecabank', 23000, TODAY, BT + '／未開封BOX（テープ付き）残り10点', BU)
set_offer(box('op05'), 'torecabank', 44000, TODAY, BT + '／未開封BOX（テープ付き）残り10点', BU)
set_offer(box('eb01'), 'torecabank', 16000, TODAY, BT + '／未開封BOX（テープ付き）残り10点', BU)

# ================= おたちゅう 12/05行（表の最終更新12/04） =================
OU = 'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/'
ON = 'おたちゅう。ポケカBOX買取表（2026年12月4日更新・行更新12/5）'
ot = {'30th': (14000, 12000), 'supervolt': (20000, 12000), 'blackbolt': (15000, 10000),
      'whiteflare': (14000, 8000)}
for k, (s, o_) in ot.items():
    set_offer(box(k), 'otachu', s, '2026-12-05', ON, OU, 'sealed')
    set_offer(box(k), 'otachu', o_, '2026-12-05', ON, OU, 'opened')

# ================= 晴れる屋2 シングル 12/06 09:41 =================
h = json.load(open(W + 'h2.json'))
prods = h['products']
HR = 'https://www.hareruya2.com/pages/buying-list?series_name=mega'


def num(code):
    m = re.search(r'(\d{3}/\d{3})', code or '')
    return m.group(1) if m else None


hcount = 0
for c in d['cards']:
    offs = [o for o in c['offers'] if o['storeId'] == 'hareruya2' and o['type'] == 'buy']
    if not offs:
        continue
    cn = num(c.get('code'))
    cands = [p for p in prods if p.get('collection_number') == cn]
    base = re.sub(r'(ex|EX|Zex|Z ex)$', '', c['name']).replace('（クリスタルタイプ）', '')
    pick = [p for p in cands if base[:4] in p['title']]
    assert len(pick) == 1, (c['id'], cn)
    o = offs[0]
    if o['price'] != pick[0]['buy_price']:
        changes.append((c['name'], 'hareruya2', o['price'], pick[0]['buy_price']))
    o['price'] = pick[0]['buy_price']
    o['asOf'] = TODAY
    o['source'] = 'actual'
    o['sourceUrl'] = HR
    o['note'] = '晴れる屋2 公式ポケカ買取リスト（2026/12/06 09:41更新）／' + cn
    hcount += 1
print('hareruya2 cards', hcount)

# ================= プレイズ（お宝創庫POS）12/06 10:21 =================
p = json.load(open(W + 'data_253.js'))
rows = p['rows']
PU = 'https://www.otakarasouko.com/traca_kaitori/'


def norm(s):
    return re.sub(r'[\s　]', '', s).replace('ex', '').replace('EX', '')


pcnt = 0
for c in d['cards']:
    offs = [o for o in c['offers'] if o['storeId'].startswith('playze_') and o['type'] == 'buy']
    if not offs:
        continue
    note0 = offs[0].get('note', '')
    m = re.search(r'／([A-Za-z0-9]+) (\d{3}/\d{3})', note0) or re.search(r'／(\d{3}/\d{3})', note0)
    code = m.group(m.lastindex) if m else None
    name = norm(c['name'])
    cands = [r for r in rows if code and isinstance(r[10], str) and r[10] == code]
    pick = [r for r in cands if name and name in norm(r[0])]
    if len(pick) != 1 and c['id'] == 'm6a-lugia':
        # POS表記「ルギア(142/103)」はカード名に「クリスタルタイプ」を含まないが型番一致で同一
        pick = cands
        print('  playze name-variant match for', c['id'], [(r[0], r[3]) for r in pick])
    if len(pick) != 1:
        print('  playze skip', c['id'], code, len(pick))
        continue
    for o in offs:
        if o['price'] != pick[0][3]:
            changes.append((c['name'], o['storeId'], o['price'], pick[0][3]))
        o['price'] = pick[0][3]
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = PU
        o['note'] = 'お宝創庫グループ本部POS価格（状態A・全店共通・2026-12-06 10:21生成）／' + code
    pcnt += 1
print('playze cards', pcnt)

print('total changes', len(changes))
for c in changes:
    print('  ', c)
print('added', added)

if not DRY:
    d['meta']['updatedAt'] = NOW
    d['meta']['disclaimer'] = d['meta']['disclaimer'].replace('2026-11-27〜12-05', '2026-11-27〜12-06')
    src = d['meta'].setdefault('sources', [])
    head = [
        'シンソク 公式 郵送買取価格一覧 ポケカ（2026-12-06 10:36時点・状態S。151 38,100→39,000、アビスアイ5,800→5,900、楽園ドラゴーナ14,500→14,000、ほか据え置き／https://shinsoku-tcg.com/yuso-kaitori）',
        'シンソク 公式 郵送買取価格一覧 ワンピース（2026-12-06 10:36時点・状態S。EB-03 10,100→10,600の一方、EB-05 7,500→7,000、OP-17 7,300→7,100、EB-01 18,200→17,600／OP-18 6,600・OP-16 7,100・EB-04 11,400・EB-02 20,100・OP-05 38,100・OP-01 28,700・PRB-01 18,100・PRB-02 8,600・HEROINES PRECIOUS 12,500は据え置き／https://shinsoku-tcg.com/yuso-kaitori/onepiece）',
        'ラントゥ（Runto）公式HP 買取カート価格（2026-12-06 10:44取得・バリエーション別。151はシュリンク有が43,000→38,000で在庫復活、シュリ無38,000→30,000／30thはシュリ有16,500→17,000、インフェルノXシュリ有14,000→13,500、ハドウシーカー6,700→6,600/6,300→6,200、ストームエメラルダのシュリ無6,200→6,000／https://runto666.com/product-category/card/）',
        '森森買取 本日の買取価格（2026年12月06日 更新・未開封BOXカテゴリ。超電ブレイカー25,000→24,000、ほか据え置き。楽園ドラゴーナは掲載なし／https://www.morimori-kaitori.jp/category/0112001）',
        'トレカバンク 郵送買取商品一覧（2026-12-06 10:41取得・397件／ハドウシーカー7,000→6,100（残り317点）・PRB-01 18,500→23,000・OP-05 38,000→44,000・EB-01 16,500→16,000／https://store.torecabank.com/mail_buy_list）',
        'おたちゅう。秋葉原5号店 ポケカBOX買取表（2026年12月4日更新・行更新12/5。30th CELEBRATION 11,000/10,000→14,000/12,000、超電ブレイカー21,000→20,000、ブラックボルト16,000→15,000、ホワイトフレア15,000→14,000／https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/）',
        '晴れる屋2 公式ポケカ買取リスト 更新日時 2026/12/06 09:41・42枚（メガルカリオZex SAR 10,000→9,500、メガアブソルZex SAR 4,300→4,000、メガガブリアスZex SAR 4,500→4,200、コルニの本気SAR 2,500→2,200、カメックスAR 1,200→800、リオルAR 400→200等12枚値下げ／https://www.hareruya2.com/pages/buying-list?series_name=mega ／ products_all.json）',
        'プレイズ（お宝創庫グループ）本部POS価格（2026-12-06 10:21 生成・状態A・全店共通／ルギア（クリスタルタイプ）142/103が16,000→10,000、ほか49枚は変動なし）',
        '買取ルデヤ ポケカ買取表（2026年12月6日 10:40現在・59商品／全種据え置き確認・https://kaitori-rudeya.com/category/detail/114）／ワンピース（同10:40現在・https://kaitori-rudeya.com/category/detail/224）',
        'トレカキャンプ 買取情報 X @Torecacamp_buy 12/06 10:43時点で未開封BOX表は未投稿（最新は12/05 19:54のADV期ポケモンex強化買取と17:05のリオル買取強化）',
        'KoDuckYa 大須店 X @KoDuckYa 12/06 00:42〜00:52はPSA10買取表（12/06付・全119種類）のみで、BOX減額なし表は10:43時点で未投稿（12/05 12:27のBOX表を据え置き）',
        'カードラボ名古屋大須店 X @osu_clabo 12/06 10:43時点で当日の投稿なし（最新は12/05 20:35のWS販売情報／買取表未投稿）',
        'トレカマスター大須 X @TCG_Master_Osu 12/06 10:03は遊戯王12/6限定WANTEDとワンピのフラシ・エクバ買取のみで、ポケカM7買取表の新規投稿なし（12/05 10:04版を維持）／三洋堂トレカ館大須 X @sanyodoTCG_osu 12/06 10:04〜10:05はワンピ・デュエマの買取保証ポストのみ／GIRAFULL名古屋大須 X @GIRAFULL_nagoya 12/06 10:05はホロカ・デュエマ予約案内のみ／竜星の嵐名古屋 X @card_arashi_n 12/06のポケカ投稿なし',
    ]
    d['meta']['sources'] = head + src
    notices = d.setdefault('notices', [])
    notices[0:0] = [
        {'date': '2026-12-06', 'shop': '朝の10:30組', 'game': 'pokeca', 'storeId': '',
         'title': '12/06朝：151がシンソク39,000・ラントゥ38,000（シュリ有復活）／30thはラントゥ17,000へ、トレカバンクはハドウシーカー6,100'
             .replace('／', '／'),
         'body': '12/06朝の各店更新を反映しました。151（ポケモンカード151）はシンソクが38,100→39,000で最高値を更新、ラントゥはシュリンク有が43,000→38,000で在庫復活（シュリ無は38,000→30,000へ大幅値下げ）しました。30th CELEBRATIONはラントゥがシュリ有16,500→17,000へ上げ、シンソク17,100・森森16,600・ルデヤ12,800は据え置きです。ハドウシーカーはラントゥ6,700→6,600（シュリ無6,200）、トレカバンクが7,000→6,100（残り317点）へ下げ、シンソク6,600・森森6,300・ルデヤ6,000は据え置き。森森は超電ブレイカー25,000→24,000、トレカバンクはOP-05が38,000→44,000・PRB-01が18,500→23,000へ上げ、EB-01は16,500→16,000。おたちゅうは12/5行の取りこぼしを反映し、30thを11,000/10,000→14,000/12,000、超電ブレイカー21,000→20,000、ブラックボルト16,000→15,000、ホワイトフレア15,000→14,000としました。' },
        {'date': '2026-12-06', 'shop': '朝の10:30組（ワンピース）', 'game': 'onepiece', 'storeId': '',
         'title': '12/06朝ワンピ：シンソクはEB-03 10,600へ上げ、EB-05 7,000・OP-17 7,100・EB-01 17,600へ下げ',
         'body': 'シンソクのワンピ郵送買取はEB-03が10,100→10,600へ上がった一方、EB-05 7,500→7,000、OP-17 7,300→7,100、EB-01 18,200→17,600へ下がりました（OP-18 6,600・OP-16 7,100・EB-04 11,400・EB-02 20,100・OP-05 38,100・OP-01 28,700・PRB-01 18,100・PRB-02 8,600・HEROINES PRECIOUS 12,500は据え置き）。トレカバンクはPRB-01が18,500→23,000、OP-05が38,000→44,000へ大幅に上がり、郵送勢で最高値になりました。ラントゥと森森のワンピBOX、ルデヤは全種据え置きです。' },
        {'date': '2026-12-06', 'shop': '晴れる屋2・プレイズ（シングル）', 'game': 'pokeca', 'storeId': 'hareruya2',
         'title': '12/06 晴れる屋2：M7のSAR・ARが値下げ（メガルカリオZex SAR 9,500、カメックスAR 800）／プレイズはルギア16,000→10,000',
         'body': '晴れる屋2の公式買取リスト（12/06 09:41更新）でシングル42枚を照合し12枚の値下げを反映しました。メガルカリオZex SAR（110/078）10,000→9,500、メガアブソルZex SAR 4,300→4,000、メガガブリアスZex SAR 4,500→4,200、コルニの本気SAR 2,500→2,200、マキシの熱血SAR 1,800→1,500、シンボラーex SAR 900→800、テレパス超エネルギーSR 800→700、メガアブソルZex SR 700→600、カメックスAR 1,200→800、キュウコンAR 500→450、リオルAR 400→200、レジギガスAR 50→30です（メガルカリオZex MUR 38,000は据え置き）。プレイズ（お宝創庫POS 12/06 10:21生成）は50枚を照合し、ルギア（クリスタルタイプ）142/103だけが16,000→10,000へ下がりました（POS表記は「ルギア(142/103)」）。' },
        {'date': '2026-12-06', 'shop': 'BOX表 未投稿の店', 'game': 'pokeca', 'storeId': '',
         'title': '12/06朝：コダック屋・カードラボ・トレカキャンプは当日BOX表が未投稿のため据え置き',
         'body': 'コダック屋大須は12/06 00:42〜00:52にPSA10買取表（12/6付・全119種類）を出したのみで、BOX減額なし表はまだ出ていません（12/05 12:27の表を据え置き）。カードラボ名古屋大須は最新が12/05 20:35のWS販売情報で当日の投稿なし、トレカキャンプは最新が12/05 19:54のADV期ポケモンex強化買取で未開封BOX表は未投稿です。トレカマスター大須は12/06 10:03に遊戯王限定WANTEDとワンピのフラシ・エクバ買取を出したのみでポケカM7表は12/05版のまま。いずれも表が出た時点で次の枠（13:25・14:35）に反映します。なおコダック屋は年末年始休業を12/29〜1/1と告知しています。' },
    ]
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('written')
else:
    print('DRY RUN')
