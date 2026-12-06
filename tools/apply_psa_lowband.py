#!/usr/bin/env python3
"""2026-12-06 PSA10 低額帯（〜5万円台）30枚を data.json に追加する。

出典（推測値なし。価格はすべて各店の公式買取表で確認）
  おたちゅう。秋葉原5号店 ポケカPSA鑑定品【PSA10】買取価格表（2026年12月5日）
    https://otachu-akiba.com/1gocard/buying_price/psa-pokemon-cards/
    表の「No（型番）／レア／商品名／買取金額／更新日付」を1行ずつ取得し、
    型番・レアリティ・カード名が一致する行だけを使った（全589行）。
  トレカクラブ 郵送買取 PSA10ポケモンカード買取価格表（2026-12-06取得）
    https://torecaclub.com/ （/api/cards/search の全502件）
    型番・カード名が一致する商品だけを使い、カード画像も同APIの image_url から取得。
    カード画像は1枚ずつ絵柄と型番を目視確認済み（assets/psa/ に保存）。

tools/psa_lowband_sources.json は上記2表から機械的に抜き出した照合結果
（id・セット・型番・レアリティ・名前・両店の価格と更新日・画像URL）。
画像はトレカクラブの商品画像（カード表面）。PSAスラブ写真ではない。
"""
import json
import pathlib
import urllib.request

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
SRC = BASE / 'tools' / 'psa_lowband_sources.json'

OT_URL = 'https://otachu-akiba.com/1gocard/buying_price/psa-pokemon-cards/'
TC_URL = 'https://torecaclub.com/'


def offer(store, price, asof, url, note):
    return {'storeId': store, 'type': 'buy', 'price': price, 'asOf': asof,
            'source': 'actual', 'sourceUrl': url, 'note': note}


def main():
    d = json.loads(P.read_text(encoding='utf-8'))
    rows = json.loads(SRC.read_text(encoding='utf-8'))
    existing = {c['id'] for c in d['psaCards']}
    new = []
    (BASE / 'assets' / 'psa').mkdir(parents=True, exist_ok=True)
    for r in rows:
        iid = r['id']
        img_path = BASE / 'assets' / 'psa' / (iid.replace('psa-', '') + '.png')
        if not img_path.exists():
            req = urllib.request.Request(r['imageUrl'], headers={'User-Agent': 'Mozilla/5.0'})
            img_path.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        item = {
            'id': iid,
            'game': 'pokeca',
            'name': r['name'],
            'code': r['code'],
            'rarity': r['rarity'],
            'set': r['set'],
            'grade': 'PSA10',
            'image': './assets/psa/' + img_path.name,
            'offers': [
                offer('otachu', r['otachuPrice'], r['otachuAsOf'], OT_URL,
                      f"おたちゅう。秋葉原5号店 PSA10買取表（{r['otachuAsOf'][5:].replace('-', '/')}更新の行・全国宅配買取）"),
                offer('torecaclub', r['torecaclubPrice'], '2026-12-06', TC_URL,
                      'トレカクラブ 郵送買取 PSA10価格表（2026-12-06取得）'),
            ],
            'note': 'おたちゅう。PSA10表とトレカクラブ価格表で型番・レアリティ・カード名を照合',
        }
        if iid in existing:
            d['psaCards'] = [c for c in d['psaCards'] if c['id'] != iid]
        new.append(item)
    d['psaCards'].extend(new)

    d['meta']['updatedAt'] = '2026-12-06T16:35:00+09:00'
    d['meta']['sources'] = [
        'おたちゅう。秋葉原5号店 ポケカPSA鑑定品【PSA10】買取価格表 2026年12月5日（全589行から型番・レアリティ・カード名・価格を1行ずつ照合して低額帯30枚を収録／https://otachu-akiba.com/1gocard/buying_price/psa-pokemon-cards/）',
        'トレカクラブ 郵送買取 PSA10ポケモンカード買取価格表（2026-12-06取得・API全502件から型番とカード名が一致する商品のみ／カード画像も同APIの image_url を1枚ずつ目視確認／https://torecaclub.com/）',
    ] + d['meta']['sources']

    notice = {
        'date': '2026-12-06',
        'shop': 'PSA10低額帯',
        'game': 'pokeca',
        'storeId': '',
        'title': '12/06：PSA10 低額帯（〜5万円台）を30枚追加＆価格帯・価格差フィルターを強化',
        'body': 'PSA10の買取比較に、おたちゅう。とトレカクラブの実買取表から〜1万円10枚・1〜3万円12枚・3〜5万円8枚の計30枚を新規収録しました（例：151のピカチュウAR 9,000〜10,000円、カメックスex SAR 23,000〜26,000円、MEGAドリームexのメガリザードンXex MA 8,000〜10,000円）。ホームとPSA10タブに「〜1万円／1〜3万円／3〜5万円／5〜10万円／10万円〜」の価格帯チップを追加し、買取ランキングと価格差ランキングの両方をワンタップで絞り込めます。PSA10タブは「最高買取順／価格差順」の切り替えも追加しました。',
    }
    d['notices'] = [notice] + d['notices']

    P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('added', len(new), 'psaCards; total', len(d['psaCards']))


if __name__ == '__main__':
    main()
