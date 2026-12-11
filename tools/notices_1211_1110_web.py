# -*- coding: utf-8 -*-
"""2026-12-11 11:10枠 シンソク・ブルロケの店舗メモ・お知らせ・updatedAt・出典を追記。"""
import datetime
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = '2026-12-11'
        s['note'] = s['note'].rstrip() + (
            ' 12/11 11:10にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'OP-18 神の支配6,500→6,600（6位タイ→5位タイ、トレカリミテッドと同額）、'
            'PRB-01 17,700→17,800、EB-01 17,800→17,300（8位のまま）の3件が変動し、'
            '他28BOXとPSA10 19枚は据え置き。BOXは買取ページの¥表示（ポケカ／ワンピース）、'
            'PSA10は減額なし表示で一致を確認。')
    if s['id'] == 'bluerocket':
        s['lastChecked'] = '2026-12-11'
        s['note'] = s['note'].rstrip() + (
            ' 12/11 11:12再取得（一覧9ページ176商品・掲載34SKU）でストームエメラルダ無6,000→6,300'
            '（ラントゥ・ホムラ秋葉原と1位タイ→単独1位）、アビスアイ無6,300→6,500（単独1位のまま）、'
            'メガドリームex無9,800→10,000（単独1位のまま）、メガブレイブ有7,500→7,700（3位→2位）・'
            '無6,900→7,000（単独1位のまま）、メガシンフォニア有7,200→7,300（シンソクと2位タイ）へ値上げ。'
            '他28SKUは据え置き。')

NOTICE = {
    'id': 'notice-1211-1110-web',
    'date': '12/11 11:10',
    'shop': 'ブルロケ秋葉原・シンソク',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ 12/11 11:12：メガブレイブ有7,700で2位・メガシンフォニア有7,300でシンソクと2位タイ／シュリンク無しも6件値上がり、シンソクはOP-18・PRB-01・EB-01が動く',
    'body': (
        '11:09のWeb組10分監視でブルロケとシンソクの変更を検知したため、11:10〜11:20に両店の公式ページを実データで取り直しました。'
        '【ブルロケ秋葉原】商品一覧9ページ176商品（10ページ目は0件）を取得し、ハナトレ掲載34SKUを買取金額（税込）で全件照合しました。'
        '変動6件はすべて値上がりで、商品ページの買取価格表示とも一致しています。'
        'メガブレイブ シュリンク有7,500→7,700円（3位→2位、1位買取ひよこ7,800・シンソク7,600を抜く）、'
        'メガシンフォニア シュリンク有7,200→7,300円（シンソク7,300と同額の2位タイ、1位買取ひよこ7,600）、'
        'ストームエメラルダ シュリンク無6,000→6,300円（ラントゥ・ホムラ秋葉原と並んでいた1位タイから単独1位）、'
        'アビスアイ シュリンク無6,300→6,500円（単独1位のまま、2位ラントゥ6,200）、'
        'メガドリームex シュリンク無9,800→10,000円（単独1位のまま、2位EXPO大須9,200）、'
        'メガブレイブ シュリンク無6,900→7,000円（単独1位のまま、2位EXPO大須6,300）です。'
        '30th CELEBRATION 18,500/17,000・アビスアイ有7,200・ムニキスゼロ7,100/6,400・メガシンフォニア無6,200・'
        '超電ブレイカー22,000/21,000・楽園ドラゴーナ14,700/14,000・テラスタルフェスex 15,000/14,000・'
        '151無30,000・EB-04 12,500・EB-03 11,000・PRB-01 17,500・OP-05 38,000・OP-01 28,200など他28SKUは据え置きです。'
        '【シンソク】公式の郵送買取価格一覧でポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・'
        'PSA10（790件から型番＋PSA10タグが一意に一致する19枚）を全件照合しました。'
        '変動はワンピBOXの3件で、OP-18 神の支配6,500→6,600円（6位タイ→5位タイ、トレカリミテッド6,600と同額／1位買取ひよこ7,300）、'
        'PRB-01 17,700→17,800円（6位のまま）、EB-01 メモリアルコレクション17,800→17,300円（8位のまま）です。'
        'ワンピBOXの他10種（EB-05 8,100・OP-17 7,700・EB-04 11,800・EB-03 10,600・PRB-02 9,100・EB-02 20,100・'
        'OP-05 38,100・OP-01 28,200・HEROINES PRECIOUS 12,000など）とポケカBOX30種、PSA10 19枚は全件据え置きでした。'
        'BOXは買取ページの¥表示（/yuso-kaitori・/yuso-kaitori/onepiece）とも一致を確認しています。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'),
}

if not any(n.get('id') == NOTICE['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, NOTICE)
if 'notices' in d and not any(n.get('id') == NOTICE['id'] for n in d['notices']):
    d['notices'].insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'ブルロケ（Blue Rocket）秋葉原昭和通り店 公式商品一覧 2026-12-11 11:12 JST'
    '（https://bluerocket-tcg.com/products?page=1..10 をcurlで実HTML取得・9ページ176商品、10ページ目は0件。'
    '掲載34SKUを買取金額（税込）で全件照合し、変動6件＝ストームエメラルダ無6,000→6,300・アビスアイ無6,300→6,500・'
    'メガドリームex無9,800→10,000・メガブレイブ有7,500→7,700／無6,900→7,000・メガシンフォニア有7,200→7,300 は'
    '/products/{id} の買取価格（税込）表示でも一致確認／https://bluerocket-tcg.com/products）',
    'シンソク 公式 郵送買取価格一覧 2026-12-11 11:10 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '変動はワンピBOX3件＝OP-18 神の支配6,500→6,600・PRB-01 17,700→17,800・EB-01 17,800→17,300。'
    '実ページの¥表示（/yuso-kaitori/onepiece で OP18 神の支配 ¥6,600・PRB01 ¥17,800・EB01 ¥17,300、'
    'ポケカBOXは /yuso-kaitori でBOXMAP 30種が一致）と確認／https://shinsoku-tcg.com/yuso-kaitori）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
print('sources', len(d['meta']['sources']))
