# -*- coding: utf-8 -*-
"""2026-12-11 14:10 シンソク反映の店舗メモ・お知らせ・updatedAt・出典を追記。"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = '2026-12-11'
        s['note'] = s['note'].rstrip() + (
            ' 12/11 14:10にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'ワンピBOXのHEROINES PRECIOUS BOX（UNOPENED_OTHER）が12,000→11,500円に値下がり（2位/2店のまま、'
            '1位買取ひよこ15,300円）。ポケカBOX18種とワンピBOXの他11種・PSA10 19枚は据え置き。'
            'BOXは実ページの¥表示（/yuso-kaitori のポケカ34カード・/yuso-kaitori/onepiece のワンピBOX25種、'
            'HEROINES PRECIOUS ¥11,500を含む）と一致。')

NOTICE = {
    'id': 'notice-1211-1410-shinsoku',
    'date': '12/11 14:10',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'onepiece',
    'title': 'シンソク 14:10更新 HEROINES PRECIOUS 12,000→11,500（2位/2店のまま・1位買取ひよこ15,300）／ポケカBOX18種・PSA10 19枚は据え置き',
    'body': (
        '14:09のWeb組10分監視でシンソクの変更を検知したため、14:11〜14:16に公式の郵送買取価格を実データで取り直しました'
        '（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS、PSA10は790件から型番＋PSA10タグが一意に一致する19枚）。'
        'BOXは買取ページの¥表示（ポケカ34カード・ワンピースはBOX25種すべて）と全件一致し、全件「減額なし」表示です。'
        '【ワンピBOX】HEROINES PRECIOUS BOXが12,000→11,500円に値下がりしました（−500円）。'
        'ハナトレで比較できるのは買取ひよこ15,300円とシンソクの2店だけで、順位は2位のまま、'
        '1位との差は3,300円から3,800円に広がっています。'
        'OP-18 神の支配6,000・OP-17 世界最強の戦士7,700・OP-16 決戦の刻7,100・EB-05 8,100・EB-04 11,800・'
        'EB-03 10,600・PRB-02 9,100・EB-02 20,100・PRB-01 17,800・EB-01 17,300・OP-05 38,100・OP-01 28,200は据え置きです。'
        '【ポケカBOX】18種すべて据え置き。ハドウシーカー6,500・30th CELEBRATION 18,700・'
        'ストームエメラルダ7,100・アビスアイ7,200・ニンジャスピナー6,600・ムニキスゼロ7,200・'
        'メガドリームex 11,000・インフェルノX 14,000・メガブレイブ7,800・メガシンフォニア7,300・'
        'ブラックボルト19,300・ホワイトフレア18,000・ロケット団の栄光18,200・熱風のアリーナ16,200・'
        'テラスタルフェスex 14,600・超電ブレイカー23,000・楽園ドラゴーナ14,000・ポケモンカード151 39,000です。'
        '【PSA10】19枚すべて据え置き（リーリエ397/SM-P 9,100,000・ロイヤルマスク085/SM-P 10,000,000・'
        'アセロラ395/SM-P 2,750,000・ルザミーネ055/050 239,000 など）。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有の同一条件内）です。'),
}

if not any(n.get('id') == NOTICE['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, NOTICE)
if 'notices' in d and not any(n.get('id') == NOTICE['id'] for n in d['notices']):
    d['notices'].insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'シンソク 公式 郵送買取価格一覧 2026-12-11 14:10 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '変動はワンピBOX1件＝HEROINES PRECIOUS 11,500（2位/2店・1位買取ひよこ15,300）、'
    'ポケカBOX18種とワンピBOXの他11種・PSA10 19枚は据え置き。'
    'BOXは実ページの¥表示（/yuso-kaitori のポケカ34カード・/yuso-kaitori/onepiece のワンピBOX25種）と'
    '全件一致／https://shinsoku-tcg.com/yuso-kaitori）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
print('sources', len(d['meta']['sources']))
