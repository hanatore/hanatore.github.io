import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-05'
DRY = '--apply' not in sys.argv
changes = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(container, storeId, price, asOf, note, url, cond=None, add=False):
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
    if add:
        container['offers'].append({
            'storeId': storeId, 'type': 'buy', 'cond': cond or 'sealed', 'price': price,
            'asOf': asOf, 'source': 'actual', 'sourceUrl': url, 'note': note,
        })
        changes.append((container.get('name') or container.get('id'), storeId, (cond or 'sealed') + '(new)', None, price))
        return True
    raise KeyError((container.get('id'), storeId, cond))


# ============ 買取EXPO 大須 公式サイト買取価格一覧（catalog API 2026-12-05 13:28 JST 更新）============
EU = 'https://kaitori-expo.com/expo-build/cms/buyback/'
EN = '買取EXPO公式 買取価格一覧（2026-12-05 13:28 JST更新・大須店13:00-19:00受付中）'
expo_sealed = {'hadou': 7100, '30th': 17500, 'megabrave': 6500, 'infernox': 13000, 'terastal': 14300,
               'f151': 38000, 'supervolt': 23000, 'paradise': 14500, 'blackbolt': 20500, 'whiteflare': 19500,
               'rocket': 18200, 'heatwave': 15700, 'munikis': 6800, 'ninjaspinner': 6300, 'abysseye': 6800,
               'stormemerald': 7200, 'megasymphonia': 6500, 'megadream': 9700}
for k, v in expo_sealed.items():
    n = EN
    if k == 'hadou':
        n = EN + '（シュリンク有は受付終了）'
    if k in ('munikis', 'blackbolt', 'whiteflare'):
        n = EN + '（シュリンク有は買取締切）'
    set_offer(box(k), 'expo', v, TODAY, n, EU, cond='sealed', add=True)
expo_opened = {'hadou': 6600, '30th': 16000, 'megabrave': 6000, 'infernox': 12300, 'terastal': 14100,
               'f151': 36500, 'supervolt': 22500, 'paradise': 14000, 'blackbolt': 18500, 'whiteflare': 18000,
               'rocket': 18000, 'heatwave': 15500, 'munikis': 6300, 'ninjaspinner': 6000, 'abysseye': 6100,
               'stormemerald': 6000, 'megasymphonia': 5800, 'megadream': 8800}
for k, v in expo_opened.items():
    set_offer(box(k), 'expo', v, TODAY, EN, EU, cond='opened', add=True)

expo_op = {'op18': 7000, 'eb03': 10200, 'eb05': 7500, 'op17': 7600, 'op16': 7400, 'eb04': 13000,
           'eb02': 20000, 'eb01': 18500, 'op05': 33000, 'op01': 25000, 'prb01': 17500, 'prb02': 8600}
for k, v in expo_op.items():
    set_offer(box(k), 'expo', v, TODAY, EN, EU, cond='sealed', add=True)

# ============ ネクストジェン 12/05 13:08 未開封BOX表（アカウント @ko7kory）============
NU = 'https://x.com/ko7kory/status/2129065460033523861'
NN = 'ネクストジェン X 12/05 13:08 ポケカ未開封BOX表（画像を原寸DL→目視照合）'
nextgen = {'hadou': 6800, '30th': 17200, 'stormemerald': 6400, 'abysseye': 5800, 'ninjaspinner': 6200,
           'munikis': 6500, 'megadream': 9500, 'infernox': 13300, 'megabrave': 6000, 'megasymphonia': 5800}
for k, v in nextgen.items():
    set_offer(box(k), 'nextgen', v, TODAY, NN, NU, cond='sealed')

# ============ 買取ひよこ 12/05 13:01 本日の買取価格（画像4枚）============
HU = 'https://x.com/kaitorihiyoko/status/2129063654238847402'
HN = '買取ひよこ 12/05 本日の買取価格（13:01投稿・画像4枚を原寸で目視照合／郵送のみ）'
hiyoko_sealed = {'hadou': 7200, '30th': 17300, 'megabrave': 6300, 'infernox': 14000, 'terastal': 14500,
                 'f151': 37500, 'supervolt': 25000, 'paradise': 14000, 'blackbolt': 19000, 'whiteflare': 18500,
                 'rocket': 18500, 'heatwave': 16000, 'munikis': 6700, 'ninjaspinner': 6500, 'abysseye': 6000,
                 'stormemerald': 6300, 'megasymphonia': 5800, 'megadream': 10000}
for k, v in hiyoko_sealed.items():
    set_offer(box(k), 'hiyoko', v, TODAY, HN, HU, cond='sealed', add=True)
hiyoko_opened = {'hadou': 6600, '30th': 16100}
for k, v in hiyoko_opened.items():
    set_offer(box(k), 'hiyoko', v, TODAY, HN, HU, cond='opened')

hiyoko_op = {'op18': 6400, 'eb03': 10500, 'eb05': 8500, 'op17': 6300, 'op16': 7000, 'eb04': 12700,
             'eb02': 23500, 'eb01': 20000, 'op05': 39000, 'op01': 30500, 'prb01': 18000, 'prb02': 8500,
             'heroinesprecious': 14500}
for k, v in hiyoko_op.items():
    set_offer(box(k), 'hiyoko', v, TODAY, HN, HU, cond='sealed', add=True)

# ============ シンソク 12/05 13:35 郵送買取価格一覧（昼改定）============
SU = 'https://shinsoku-tcg.com/yuso-kaitori'
SN = 'シンソク 12/05 郵送買取価格一覧 ポケカ（状態S・減額なし／13:35取得）'
set_offer(box('hadou'), 'shinsoku', 6600, TODAY, SN, SU, cond='sealed')

# ============ コダック屋 大須 12/05 12:27 減額なしBOX表（画像2枚）============
KU = 'https://x.com/KoDuckYa/status/2129054965822087300'
KN = 'KoDuckYa大須 12/05 12:27 BOX減額なし買取表（画像を原寸DL→絵柄・価格を目視照合）'
koduckya = {'hadou': 6300, '30th': 16000, 'stormemerald': 6100, 'abysseye': 5600, 'megabrave': 6000,
            'megasymphonia': 6000, 'megadream': 9300, 'infernox': 11800, 'ninjaspinner': 5800,
            'munikis': 5800, 'blackbolt': 18000, 'whiteflare': 18000, 'rocket': 17000, 'heatwave': 15000,
            'terastal': 13000, 'supervolt': 20000, 'paradise': 13500, 'f151': 31500}
for k, v in koduckya.items():
    set_offer(box(k), 'koduckya', v, TODAY, KN, KU, cond='sealed')

# ============ アムタフ 名古屋大須 12/05 12:00オープン BOX表 ============
AU = 'https://x.com/AMTAF_SHOP_2/status/2129047028009447875'
AN = 'アムタフ 12/05 12:00オープンBOX表（数量限定・減額査定なし／画像を原寸DL→目視照合）'
AU2 = 'https://x.com/AMTAF_SHOP_2/status/2129047377252393308'
AN2 = 'アムタフ 12/05 ポケモンBOX表 SV/SW/SM（画像4枚を原寸DL→目視照合）'
amtaf_sealed = {'hadou': 6700, '30th': 16500, 'megabrave': 6000, 'megasymphonia': 5500, 'stormemerald': 6000,
                'ninjaspinner': 6000, 'megadream': 9200, 'infernox': 13000, 'abysseye': 6000, 'munikis': 6000}
for k, v in amtaf_sealed.items():
    set_offer(box(k), 'amtaf', v, TODAY, AN, AU, cond='sealed', add=True)
amtaf_opened = {'hadou': 6000, '30th': 14500, 'megabrave': 5200, 'megasymphonia': 4700, 'stormemerald': 5000,
                'ninjaspinner': 5000, 'megadream': 8200, 'infernox': 10000, 'abysseye': 5000, 'munikis': 5000}
for k, v in amtaf_opened.items():
    set_offer(box(k), 'amtaf', v, TODAY, AN, AU, cond='opened', add=True)
amtaf_sv = {'terastal': (14500, 13000), 'f151': (38000, 33000), 'supervolt': (25000, 22000),
            'paradise': (14500, 13000), 'blackbolt': (20000, 18000), 'whiteflare': (19000, 17000),
            'rocket': (18500, 16500), 'heatwave': (17000, 15000)}
for k, (s, o_) in amtaf_sv.items():
    set_offer(box(k), 'amtaf', s, TODAY, AN2, AU2, cond='sealed', add=True)
    set_offer(box(k), 'amtaf', o_, TODAY, AN2, AU2, cond='opened', add=True)

AUO = 'https://x.com/AMTAF_SHOP_2/status/2129047227910037722'
ANO = 'アムタフ 12/05 ワンピBOX表（画像2枚を原寸DL→目視照合）'
amtaf_op = {'op01': 30000, 'op05': 35000, 'op16': 7000, 'op17': 6500, 'op18': 5500, 'eb01': 17000,
            'eb02': 20000, 'eb03': 10500, 'eb04': 12000, 'eb05': 6000, 'prb01': 17000, 'prb02': 8500}
for k, v in amtaf_op.items():
    set_offer(box(k), 'amtaf', v, TODAY, ANO, AUO, cond='sealed')

# ============ おたちゅう 秋葉原5号店 12/5 行更新分 ============
OU = 'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/'
ON = 'おたちゅう。秋葉原5号店 ポケカBOX買取表（行更新12/5）'
set_offer(box('f151'), 'otachu', 30000, TODAY, ON, OU, cond='sealed')
set_offer(box('f151'), 'otachu', 25000, TODAY, ON, OU, cond='opened')
set_offer(box('infernox'), 'otachu', 8500, TODAY, ON, OU, cond='opened')
set_offer(box('abysseye'), 'otachu', 4000, TODAY, ON, OU, cond='opened')

print('changes:', len(changes))
for c in changes:
    print('  ', c)

if not DRY:
    d['meta']['updatedAt'] = '2026-12-05T13:45:00+09:00'
    d['meta']['sources'] = d['meta']['sources'] + [
        '買取EXPO 公式サイト 買取価格一覧 最終更新 2026-12-05 13:28 JST（catalog API・1,047商品。ハドウシーカー7,100／シュリ無6,600・30th17,500／16,000・ストームエメラルダ7,200・アビスアイ6,800・メガブレイブ6,500・メガシンフォニア6,500・ニンジャスピナー6,300／6,000・ロケット団18,200・熱風15,700・151 38,000／36,500・ワンピはOP-18 7,000・OP-17 7,600・EB-05 7,500／ハドウシーカーのシュリンク有は上限300件で受付終了、ムニキス・ブラックボルト・ホワイトフレアのシュリ有は買取締切／https://kaitori-expo.com/expo-build/cms/buyback/）',
        'ネクストジェン X @ko7kory 12/05 13:08 ポケカ未開封BOX表（画像を原寸DL→目視照合：ハドウシーカー7,100→6,800・30th 17,200・ストームエメラルダ6,400・アビスアイ5,800・ニンジャスピナー6,200・ムニキスゼロ6,500・メガドリームex9,500・インフェルノX13,300・メガブレイブ6,000・メガシンフォニア5,800／https://x.com/ko7kory/status/2129065460033523861）',
        '買取ひよこ X @kaitorihiyoko 12/05 13:01 本日の買取価格（画像4枚を原寸DL→目視照合：ハドウシーカー7,200／6,800・30th17,300／16,100・ストームエメラルダ6,300・アビスアイ6,600・ニンジャスピナー6,500・ムニキスゼロ6,700・メガドリームex10,000・インフェルノX14,000・メガブレイブ6,300・151 37,500／ワンピはOP-18 6,400・EB-05 8,000・OP-17 6,300・OP-16 7,000・EB-02 23,500・EB-01 20,600・HEROINES PRECIOUS 14,300／https://x.com/kaitorihiyoko/status/2129063654238847402）',
        'シンソク 公式 郵送買取価格一覧 ポケカ（2026-12-05 13:35取得・状態S・昼改定でハドウシーカー6,700→6,600、ほか据え置き／https://shinsoku-tcg.com/yuso-kaitori）',
        'KoDuckYa 大須店 X @KoDuckYa 12/05 12:27 減額なしBOX買取表（画像2枚を原寸DL→絵柄・価格を目視照合。12/4夕方のシステム障害による買取一時停止から復旧し当日表を投稿：ハドウシーカー6,300・30th16,000・ストームエメラルダ6,100・メガブレイブ6,000・メガシンフォニア6,000・インフェルノX11,800・151 31,500／https://x.com/KoDuckYa/status/2129054965822087300）',
        'アムタフ名古屋大須店 X @AMTAF_SHOP_2 12/05 11:55〜12:06 12時オープンBOX表（画像を原寸DL→目視照合：ハドウシーカー6,700／6,000・30th16,500／14,500・メガドリームex9,200／8,200・ブラックボルト20,000／18,000・151 38,000／33,000・OP-18 5,500・OP-17 6,500／https://x.com/AMTAF_SHOP_2/status/2129047028009447875 ・https://x.com/AMTAF_SHOP_2/status/2129047377252393308 ・https://x.com/AMTAF_SHOP_2/status/2129047227910037722）',
        'トレカキャンプ 買取情報 X @Torecacamp_buy 12/05 13:30時点で未開封BOX表は未投稿（11:30〜11:33のPSA10表3枚と09:30台の151・テラスタルフェスex・シャイニートレジャーex単体表のみ）',
        'カードラボ名古屋大須店 X @osu_clabo 12/05 13:30時点で当日の買取表は未投稿（10:00のデジモン・遊戯王新作販売情報のみ）',
        'おたちゅう。秋葉原5号店 ポケカBOX買取表（2026年12月4日付・行更新12/5。151 35,000→30,000／シュリ無25,000、インフェルノXシュリ無9,000→8,500／https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/）',
    ]
    notices = d.setdefault('notices', [])
    notices[0:0] = [
        {'date': '2026-12-05', 'shop': '13:25枠（EXPO・ネクストジェン・ひよこ・アムタフ）', 'game': 'pokeca', 'storeId': '',
         'title': '12/05昼：ハドウシーカーが値を下げ、ひよこ7,200が最高値／30thはEXPO17,500で最高値',
         'body': '13時以降更新の4店を反映しました。ハドウシーカーはひよこ7,200（据え置き）が最高値で、ネクストジェン7,100→6,800、アムタフ7,100→6,700（シュリ無6,600→6,000）、EXPOは7,100のままシュリンク有が上限300件で受付終了、シンソクも昼改定で6,700→6,600へ下がりました。30th CELEBRATIONはEXPO17,000→17,500が最高値、ひよこ17,300据え置き、ネクストジェン16,900→17,200、アムタフ16,300→16,500（シュリ無14,300→14,500）。EXPOはストームエメラルダ7,000→7,200、アビスアイ6,300→6,800、メガブレイブ6,300→6,500、メガシンフォニア6,300→6,500、ロケット団の栄光17,000台→18,200、熱風のアリーナ15,500台→15,700と上げ、超電ブレイカー23,500→23,000、151は37,000→38,000。ひよこはアビスアイ6,000→6,600、ストームエメラルダ6,200→6,300、30thシュリ無16,000→16,100。アムタフはメガシンフォニア5,500→6,000、ストームエメラルダ5,800→6,000、アビスアイ5,800→6,000が上がり、ムニキスゼロ6,000→5,500、メガブレイブ以外のMEGA系はほぼ横ばいです。ネクストジェンはメガドリームex9,000→9,500、インフェルノX12,800→13,300、ニンジャスピナー6,100→6,200、ムニキスゼロ6,200→6,500へ上げました。'},
        {'date': '2026-12-05', 'shop': '13:25枠（ワンピース）', 'game': 'onepiece', 'storeId': '',
         'title': '12/05昼ワンピ：EXPOがOP-18 7,000・OP-17 7,600へ／アムタフはOP-05 35,000・OP-01 30,000へ下げ',
         'body': '買取EXPOはOP-18 6,600→7,000、OP-17 7,200→7,600へ上げ、OP-16 7,400・EB-05 7,500・EB-03 10,200・EB-04 13,000は据え置きです。ひよこはOP-18 6,600→6,400、OP-17 6,500→6,300へ下げた一方、EB-05 7,500→8,000、EB-02 23,000→23,500、EB-01 20,000→20,600が上がりました。アムタフはOP-05 38,000→35,000、OP-01 31,500→30,000、OP-16 8,000→7,000、EB-02 23,000→20,000、EB-04 13,000→12,000、PRB-01 18,000→17,000へ下げ、OP-18 5,000→5,500、EB-05 5,500→6,000は上げています。'},
        {'date': '2026-12-05', 'shop': 'コダック屋 大須（復旧）・おたちゅう', 'game': 'pokeca', 'storeId': 'koduckya',
         'title': '12/05：コダック屋大須が買取再開、BOX減額なし表を12:27に投稿／おたちゅうは151 30,000へ',
         'body': 'コダック屋大須は12/04夕方のシステム障害による買取一時停止から復旧し、12/05 12:27に当日の減額なしBOX買取表を投稿しました（12/05 12:11にはPSA10買取の更新もあり）。ハドウシーカー6,500→6,300、ストームエメラルダ6,000→6,100、メガブレイブ5,800→6,000、メガシンフォニア5,600→6,000が動き、ニンジャスピナー6,000→5,800、ムニキスゼロ6,000→5,800、151は31,500据え置きです。おたちゅう。は12/4付の表で行更新12/5が入り、151が35,000→30,000（シュリ無25,000）、インフェルノXシュリ無9,000→8,500になりました。トレカキャンプは13:30時点で未開封BOX表が未投稿、カードラボは当日の買取表なしのため据え置きです。'},
    ]
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('written')
