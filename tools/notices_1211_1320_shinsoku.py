# -*- coding: utf-8 -*-
"""2026-12-11 13:20 シンソク反映の店舗メモ・お知らせ・updatedAt・出典を追記。"""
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
            ' 12/11 13:20にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'ポケカBOXが5件値上がり（メガブレイブ7,600→7,800で買取ひよこと同額の1位タイ、'
            '30th CELEBRATION 18,500→18,700で4店並んだ2位タイから単独2位、'
            'MEGAドリームex 10,800→11,000で4位タイから単独2位、'
            'インフェルノX 13,600→14,000（5位のまま）、ムニキスゼロ7,100→7,200で単独2位）。'
            'ハドウシーカー6,500・ストームエメラルダ7,100・アビスアイ7,200・ニンジャスピナー6,600・'
            'メガシンフォニア7,300・ブラックボルト19,300・ホワイトフレア18,000・ロケット団の栄光18,200・'
            '熱風のアリーナ16,200・テラスタルフェスex 14,600・超電ブレイカー23,000・楽園ドラゴーナ14,000・151 39,000、'
            'ワンピBOX25種とHEROINES PRECIOUS 12,000、PSA10 19枚は据え置き。'
            'BOXは実ページの¥表示（/yuso-kaitori の40カード・/yuso-kaitori/onepiece）と全件一致、'
            'PSA10は商品ページの「状態SでX円（2026年12月11日時点）」表記でスポット確認。')

NOTICE = {
    'id': 'notice-1211-1320-shinsoku',
    'date': '12/11 13:20',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'pokeca',
    'title': 'シンソク 13:20更新 メガブレイブ7,600→7,800で買取ひよこと1位タイ／30th CELEBRATION 18,700で単独2位・MEGAドリームex 11,000で2位・インフェルノX 14,000・ムニキスゼロ7,200',
    'body': (
        '13:19のWeb組10分監視でシンソクの変更を検知したため、13:20〜13:22に公式の郵送買取価格を実データで取り直しました'
        '（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS、PSA10は790件から型番＋PSA10タグが一意に一致する19枚）。'
        'BOXは買取ページの¥表示（ポケカ40カード・ワンピース）と31BOX全件一致、PSA10は商品ページの'
        '「郵送買取価格は、状態SでX円（2026年12月11日時点）」表記でリーリエ397/SM-P 9,100,000円・'
        'マオ055/050 126,000円の2枚をスポット確認しています。全件「減額なし」表示です。'
        '【ポケカBOX】5件が値上がり、値下がりはありません。'
        'メガブレイブが7,600→7,800円（3位→1位タイ、買取ひよこ7,800円と同額／3位ブルロケ秋葉原7,700円）、'
        '30th CELEBRATIONが18,500→18,700円（EXPO大須・買取サムライ・ブルロケ秋葉原の18,500円と4店で並んだ2位タイから単独2位へ。'
        '1位買取ひよこ19,100円まで400円）、'
        'MEGAドリームexが10,800→11,000円（買取サムライ10,800円と並んだ4位タイから単独2位へ。'
        '1位買取ひよこ11,100円まで100円、3位タイEXPO大須・ブルロケ秋葉原10,900円）、'
        'インフェルノXが13,600→14,000円（5位のまま、4位タイのフルアヘッド・トレカラウンジ別館14,500円まで500円。'
        '1位買取ひよこ15,900円・2位らいおん15,000円）、'
        'ムニキスゼロが7,100→7,200円（ブルロケ秋葉原7,100円と並んだ2位タイから単独2位へ。'
        '1位フルアヘッド8,000円）です。'
        'ハドウシーカー6,500・ストームエメラルダ7,100・アビスアイ7,200・ニンジャスピナー6,600・'
        'メガシンフォニア7,300・ブラックボルト19,300・ホワイトフレア18,000・ロケット団の栄光18,200・'
        '熱風のアリーナ16,200・テラスタルフェスex 14,600・超電ブレイカー23,000・楽園ドラゴーナ14,000・'
        'ポケモンカード151 39,000は据え置きです。'
        '【ワンピBOX】12種すべて据え置き。OP-18 神の支配6,600・OP-17 世界最強の戦士7,700・OP-16 決戦の刻7,100・'
        'EB-05 8,100・EB-04 11,800・EB-03 10,600・PRB-02 9,100・EB-02 20,100・PRB-01 17,800・EB-01 17,300・'
        'OP-05 38,100・OP-01 28,200、HEROINES PRECIOUS 12,000です。'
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
    'シンソク 公式 郵送買取価格一覧 2026-12-11 13:20 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '値上がりはBOX5件＝メガブレイブ7,800・30th CELEBRATION 18,700・MEGAドリームex 11,000・'
    'インフェルノX 14,000・ムニキスゼロ7,200、PSA10は据え置き。'
    'BOXは実ページの¥表示（/yuso-kaitori・/yuso-kaitori/onepiece）と全件一致、'
    'PSA10は商品ページの「状態SでX円（2026年12月11日時点）」表記と一致／https://shinsoku-tcg.com/yuso-kaitori）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
print('sources', len(d['meta']['sources']))
