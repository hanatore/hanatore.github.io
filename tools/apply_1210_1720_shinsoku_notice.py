# -*- coding: utf-8 -*-
"""2026-12-10 17:20枠の2段目: お知らせ・meta・店舗noteを更新（価格は apply_1210_1720_shinsoku.py で反映済み）。"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 17:20'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

N = {
    'id': 'notice-1210-1720-shinsoku',
    'date': SLOT,
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'pokeca',
    'title': 'シンソク ポケカBOX4件値上がり ストームエメラルダ7,100・ニンジャスピナー6,600・メガブレイブ7,600・熱風のアリーナ16,200（ワンピBOX・PSA10は据え置き）',
    'body': (
        '17:19のWeb組10分監視でシンソクの変更を検知し、公式の郵送買取価格を実データで全件取り直しました'
        '（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10は型番＋PSA10タグが一意に一致する19枚。'
        '埋め込みJSONの状態S価格と実ページの¥表示を4件とも突合し一致）。'
        '変動はポケカBOXの4件の値上がりです。'
        'ストームエメラルダが7,000→7,100円で2位タイ→単独2位（1位買取ひよこ7,500円、同額だった買取サムライ・ブルロケ秋葉原7,000円を抜いた）。'
        'ニンジャスピナーが6,500→6,600円で4位タイ→単独4位（1位らいおん7,200円・2位フルアヘッド7,000円・3位買取ひよこ6,700円、森森買取6,500円を抜いた）。'
        'メガブレイブが7,500→7,600円で2位タイ→単独2位（1位買取ひよこ7,800円、ブルロケ秋葉原7,500円を抜いた）。'
        '熱風のアリーナが16,000→16,200円で6位タイ→単独6位（1位アムタフ大須17,000円、5位らいおん16,500円）。'
        'その他のポケカBOX（ハドウシーカー6,600・30th CELEBRATION 18,500・アビスアイ7,200・'
        'ムニキスゼロ7,100・インフェルノX 13,500・メガシンフォニア7,200・MEGAドリームex 10,800・'
        'ブラックボルト19,300・ホワイトフレア18,000・151 39,000・超電ブレイカー23,000・'
        'テラスタルフェスex 14,600・楽園ドラゴーナ14,000など）、ワンピBOX25種（EB-05 8,100・PRB-02 9,100・'
        'EB-03 10,600・OP-18 6,400・OP-17 7,500）、HEROINES PRECIOUS 12,000円、PSA10 19枚は全件据え置きです。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
        '本日のシンソクのポケカBOX値上げは04:20（6件）・14:20（6件）に続く3回目で、'
        'メガブレイブは本日7,200→7,600と400円上がったことになります。'
    ),
}

for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'シンソク 公式 郵送買取価格一覧 2026-12-10 17:20 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '変動はポケカBOX4件の値上がり＝ストームエメラルダ7,100・ニンジャスピナー6,600・メガブレイブ7,600・'
    '熱風のアリーナ16,200。4件とも実ページの¥表示（7,100／6,600／7,600／16,200）と埋め込みJSONの状態S価格が一致。'
    'ワンピBOX25種とPSA10は全件据え置き／https://shinsoku-tcg.com/yuso-kaitori）',
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 17:20にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'ポケカBOXが4件値上がり（ストームエメラルダ7,000→7,100で単独2位、ニンジャスピナー6,500→6,600で単独4位、'
            'メガブレイブ7,500→7,600で単独2位、熱風のアリーナ16,000→16,200で単独6位）。'
            '実ページの¥表示とも一致。他のポケカBOX（ハドウシーカー6,600・30th 18,500・アビスアイ7,200・151 39,000など）、'
            'ワンピBOX25種（EB-05 8,100・PRB-02 9,100・EB-03 10,600・OP-18 6,400）、HEROINES PRECIOUS 12,000、'
            'PSA10は全件据え置き。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
print('notice id', d['meta']['notices'][0]['id'], d['notices'][0]['id'])
