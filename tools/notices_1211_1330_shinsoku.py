# -*- coding: utf-8 -*-
"""2026-12-11 13:30 シンソク反映の店舗メモ・お知らせ・updatedAt・出典を追記。"""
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
            ' 12/11 13:30にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'ワンピBOXのOP-18 神の支配が6,600→6,000円（5位タイ→8位タイ、1位買取ひよこ7,300円・'
            '7位ホムラ秋葉原6,300円・同額8位タイにらいおん・おたちゅう秋葉原6,000円）で、'
            'ポケカBOX18種とワンピBOXの他11種・HEROINES PRECIOUS 12,000・PSA10 19枚は据え置き。'
            'BOXは実ページの¥表示（/yuso-kaitori の40カード・/yuso-kaitori/onepiece）と'
            '掲載31BOXのうち30BOXで一致（超電ブレイカー23,000はページの表示枠外）。')

NOTICE = {
    'id': 'notice-1211-1330-shinsoku',
    'date': '12/11 13:30',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'onepiece',
    'title': 'シンソク 13:30更新 OP-18 神の支配 6,600→6,000で5位タイ→8位タイ（1位買取ひよこ7,300）／ポケカBOX18種・PSA10 19枚は据え置き',
    'body': (
        '13:29のWeb組10分監視でシンソクの変更を検知したため、13:29〜13:32に公式の郵送買取価格を実データで取り直しました'
        '（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS、PSA10は790件から型番＋PSA10タグが一意に一致する19枚）。'
        'BOXは買取ページの¥表示（ポケカ40カード・ワンピース40カード）と掲載31BOXのうち30BOXで一致しています'
        '（超電ブレイカー23,000円はページの表示枠に入っておらず、APIの状態S価格のみで確認）。全件「減額なし」表示です。'
        '【ワンピBOX】OP-18 神の支配が6,600→6,000円に値下がりしました。'
        'トレカリミテッド6,600円と並んでいた5位タイから、8位タイ（14店中）へ後退しています。'
        '上は1位買取ひよこ7,300円・2位タイEXPO大須と買取番長7,000円・4位買取サムライ6,800円・'
        '5位トレカリミテッド6,600円・6位ラントゥ6,500円・7位ホムラ秋葉原6,300円、'
        '同額8位タイはらいおん6,000円・おたちゅう秋葉原6,000円です。'
        'OP-17 世界最強の戦士7,700・OP-16 決戦の刻7,100・EB-05 8,100・EB-04 11,800・EB-03 10,600・'
        'PRB-02 9,100・EB-02 20,100・PRB-01 17,800・EB-01 17,300・OP-05 38,100・OP-01 28,200、'
        'HEROINES PRECIOUS 12,000は据え置きです。'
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
    'シンソク 公式 郵送買取価格一覧 2026-12-11 13:30 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '変動はワンピBOX1件＝OP-18 神の支配6,000（5位タイ→8位タイ）、ポケカBOX18種とPSA10 19枚は据え置き。'
    'BOXは実ページの¥表示（/yuso-kaitori・/yuso-kaitori/onepiece）と30/31BOXが一致'
    '（超電ブレイカーはページ表示枠外）／https://shinsoku-tcg.com/yuso-kaitori）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
print('sources', len(d['meta']['sources']))
