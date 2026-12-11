# -*- coding: utf-8 -*-
"""2026-12-11 10:20枠 シンソク・海峡通信の店舗メモ・お知らせ・updatedAt・出典を追記。"""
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
            ' 12/11 10:20にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'ワンピBOXのOP-18 神の支配が6,600→6,500円（5位タイ→6位タイ、1位買取ひよこ7,300）で、'
            '他の30BOXとPSA10 19枚は全件据え置き。BOXは買取ページの¥表示（ポケカ／ワンピース）、'
            'PSA10は減額なし表示で一致を確認。')
    if s['id'] == 'kaikyo':
        s['lastChecked'] = '2026-12-11'
        s['note'] = s['note'].rstrip() + (
            ' 12/11 10:22に更新日:2026年12月11日の表を全31商品・2ページで再確認'
            '（1ページ目20件は実HTML、2ページ目11件はブラウザでページャー2を押して取得）。'
            '掲載5BOXはハドウシーカー6,400・30th CELEBRATION 15,000・ストームエメラルダ6,000・'
            'MEGAドリームex 9,500・151 40,500で据え置き。'
            '30th CELEBRATION カードセット9種セットが12,300円で新たに「強化」タグ付きで掲載（BOX枠なし・バラ買取不可）。'
            'エーフィ・ブラッキー9,000・FUTURISTIC BOX 40,000・イーブイヒーローズ110,000・蒼空ストリーム180,000・'
            'タッグオールスターズ181,000・25th GOLDEN BOX 155,000も据え置き。'
            '2ページ目はダークファンタズマ18,500（12/10は1ページ目に掲載）・Pokemon GO 20,000・シャイニースターV 17,000・'
            'ダブルブレイズ95,000・スカイレジェンド100,000・25th ANNIVERSARY COLLECTION 48,000・黒炎の支配者15,000・'
            'バイオレットex 8,800・VSTARユニバース25,000・VMAXクライマックス25,000・25th ANNIVERSARY GOLDEN BOX 155,000。'
            'Pokemon GO Plus+は6,500（トレカ対象外）。')

NOTICE = {
    'id': 'notice-1211-1020-web',
    'date': '12/11 10:20',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'onepiece',
    'title': 'シンソク 12/11 10:20：OP-18 神の支配 6,600→6,500で5位タイ→6位タイ（1位 買取ひよこ7,300）／海峡通信は掲載5BOX据え置き・30th 9種セット12,300が新規',
    'body': (
        '10:19のWeb組10分監視でシンソクと海峡通信の変更を検知したため、10:20〜10:23に両店の公式ページを実データで取り直しました。'
        '【シンソク】公式の郵送買取価格一覧でポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10（790件から型番＋PSA10タグが一意に一致する19枚）を全件照合し、'
        '変動はワンピBOXのOP-18 神の支配が6,600→6,500円の1件だけでした。'
        '6,600円で並んでいた5位タイ（トレカリミテッドと同額）から、ラントゥ6,500円と同額の6位タイへ後退しています。'
        '1位は買取ひよこ7,300円、2位はEXPO大須・買取番長7,000円、4位買取サムライ6,800円。'
        '買取ページの¥表示も6,500円で一致を確認しました。'
        'ポケカBOX30種はハドウシーカー6,500・30th CELEBRATION 18,500・ストームエメラルダ7,100・アビスアイ7,200・'
        'ニンジャスピナー6,600・ムニキスゼロ7,100・メガドリームex 10,800・インフェルノX 13,600・メガブレイブ7,600・'
        'メガシンフォニア7,300・ブラックボルト19,300・ホワイトフレア18,000・ロケット団の栄光18,200・熱風のアリーナ16,200・'
        'テラスタルフェスex 14,600・超電ブレイカー23,000・楽園ドラゴーナ14,000・151 39,000ですべて据え置き、'
        'ワンピBOXはOP-17 7,700・OP-16 7,100・EB-05 8,100・EB-04 11,800・EB-03 10,600・PRB-02 9,100・EB-02 20,100・'
        'PRB-01 17,700・EB-01 17,800・OP-05 38,100・OP-01 28,200・HEROINES PRECIOUS 12,000で据え置きです。'
        'PSA10 19枚も全件据え置きでした（リーリエ397/SM-P 9,100,000・ロイヤルマスク085/SM-P 10,000,000 など）。'
        '【海峡通信】10:22時点の表は更新日:2026年12月11日で、全31商品（1ページ目20件・2ページ目11件）を1件ずつ確認しました。'
        'ハナトレ掲載の5BOXはハドウシーカー6,400・30th CELEBRATION 15,000・ストームエメラルダ6,000・MEGAドリームex 9,500・'
        '151 40,500で据え置きです（12/10 16:41の確認値と同じ）。'
        '30th CELEBRATION カードセット9種セット（バラ買取不可）が12,300円で新しく「強化」タグ付きで並びました。'
        'BOX枠のない商品はこれまでどおり店舗noteに控えており、エーフィ・ブラッキー9,000・FUTURISTIC BOX 40,000も据え置きです。'
        '10:19検知分のページ1の差分は、ハドウシーカーが12/10 16:41に記録した6,400円から動いていないこと、'
        'Pokemon GO Plus+が8,000→6,500（トレカ対象外）となったこと、ダークファンタズマがページ2へ移動したこと（18,500で据え置き）によるものです。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有の同一条件内）です。'),
}

if not any(n.get('id') == NOTICE['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, NOTICE)
if 'notices' in d and not any(n.get('id') == NOTICE['id'] for n in d['notices']):
    d['notices'].insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'シンソク 公式 郵送買取価格一覧 2026-12-11 10:20 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '変動はワンピBOX1件＝OP-18 神の支配6,600→6,500のみで、ポケカBOX30種・ワンピBOXの他11種・PSA10 19枚は据え置き。'
    '実ページの¥表示（/yuso-kaitori/onepiece で OP18 神の支配 ¥6,500、ポケカBOXは /yuso-kaitori で全種一致）と確認／'
    'https://shinsoku-tcg.com/yuso-kaitori）',
    '海峡通信（モバイル一番）名古屋大須店 公式サイト 2026-12-11 10:22 JST'
    '（ポケモン トレーディングカード買取表 更新日:2026年12月11日・全31商品2ページ。1ページ目20件はcurl実HTML、'
    '2ページ目11件はブラウザでページャー2を押して取得し1商品ずつ照合。掲載5BOX＝ハドウシーカー6,400・'
    '30th CELEBRATION 15,000・ストームエメラルダ6,000・MEGAドリームex 9,500・151 40,500は据え置き。'
    'エーフィ・ブラッキー9,000・FUTURISTIC BOX 40,000。30th カードセット9種セット12,300が新規掲載（BOX枠なし）。'
    'ページ2はダークファンタズマ18,500・Pokemon GO 20,000・シャイニースターV 17,000・ダブルブレイズ95,000・'
    'スカイレジェンド100,000・25th ANNIVERSARY COLLECTION 48,000・黒炎の支配者15,000・バイオレットex 8,800・'
    'VSTARユニバース25,000・VMAXクライマックス25,000・25th GOLDEN BOX 155,000／'
    'https://www.mobile-ichiban.com/Prod/3/04）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
print('sources', len(d['meta']['sources']))
