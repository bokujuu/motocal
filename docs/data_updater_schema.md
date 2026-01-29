# データ更新時のスキーマ基準（壊してはいけないフィールド）

**目的**: `armData.json` / `charaData.json` を自動更新する際、計算機の期待仕様と互換性を保つため、必須フィールド・型・参照元を明文化する。

---

## armData.json（武器）

- **トップレベル**: オブジェクト。キーは**日本語名称**（例: `"ソル・レムナント"`, `"[4凸]ソル・レムナント"`）。UI・計算ロジックはこのキーで参照するため、**キー変更は破壊的**。新規追加のみ推奨。
- **各エントリで必須**:
  - `ja` (string): 表示名（キーと一致させる）
  - `element` (string): `"fire"` | `"water"` | `"earth"` | `"wind"` | `"light"` | `"dark"` | `"all"` | `"none"`
  - `type` (string): `"sword"` | `"gun"` | `"dagger"` | `"spear"` | `"axe"` | `"wand"` | `"fist"` | `"bow"` | `"music"` | `"katana"`
  - `skill1`, `skill2`, `skill3` (string): 計算機内部スキルID（`global_const.js` / `arm_data_converter.py` の skillnamelist に存在する値）。`"non"` は無スキル。
  - `element2`, `element3` (string): 上記と同様の属性値
  - `minhp`, `minattack` (number): Lv1時のHP/攻撃力
  - `hp`, `attack` (number): 最大Lv時のHP/攻撃力
  - `series` (string): `"none"` | `"epic"` | `"grand"` 等
  - `slvmax` (number): スキルLv上限（10/15/20等）
  - `maxlv` (number): 武器Lv上限（100/120/150/200）
  - `imageURL` (string): **必ず** `"./imgs/<id>.png"` 形式。`<id>` は拡張子なしファイル名（例: `1040311800.png` → `"./imgs/1040311800.png"`）
  - `en` (string): 英語名（翻訳用）
- **条件付き**:
  - 4凸/5凸時: `hplv100`, `attacklv100`（slvmax>=15）、`hplv150`, `attacklv150`（slvmax>=20）。SRの75/120の場合は `hplv75`, `attacklv75`。
- **参照元**: `src/template.js`（武器テンプレ一覧）、`src/global_logic.js`（skill1等で skilltypes 参照）、`scripts/arm_data_converter.py`（出力形式の真実の情報源）。

---

## charaData.json（キャラ）

- **トップレベル**: オブジェクト。キーは**日本語名称**（例: `"[最終]ウーノ"`, `"マリア・テレサ"`）。同上、キーは変更しない。
- **各エントリで必須**:
  - `name`, `ja` (string): 表示名（キーと一致）
  - `element` (string): fire/water/earth/wind/light/dark
  - `type` (string): `"attack"` | `"defense"` | `"heal"` | `"balance"` | `"pecu"`
  - `race` (string): human/doraf/erune/havin 等（`chara_data_converter.py` の racelist）
  - `sex` (string): `"male"` | `"female"` | `"other"` 等
  - `fav1`, `fav2` (string): 得意武器（armTypes と同様）。`"none"` 可
  - `support`, `support2`, `support3` (string): サポートアビリティの**内部ID**（supportAbilist のキー）。`"none"` 可
  - `minhp`, `hp`, `minattack`, `attack` (string の数字): 最小/最大HP・攻撃力
  - `baseDA`, `baseTA` (number): 二連/三連率
  - `ougiRatio` (number): 奥義倍率
  - `imageURL` (string): **必ず** `"./charaimgs/<id>.png"` 形式（例: `"./charaimgs/3040030000_03.png"`）
  - `en` (string): 英語名
- **参照元**: `src/template.js`（キャラテンプレ）、`src/global_logic.js`（name, element, attack, hp 等）、`scripts/chara_data_converter.py`（supportAbilist 等）。

---

## 画像ID規則

- **武器**: `armData.json` の `imageURL` から `./imgs/` を除いた部分が画像ファイル名（例: `1040311800.png`）。GBFALでは武器IDで検索可能。
- **キャラ**: `imageURL` から `./charaimgs/` を除いた部分（例: `3040030000_03.png`）。GBFALではキャラ/スキンIDで検索可能。

---

## 更新時の禁止事項

1. 既存エントリの**キー（日本語名）を変更・削除**しない（参照が壊れる）。
2. `skill1`/`support*` 等の**内部IDを** wiki の見出し文字列のままにしない。必ず既存 converter のマッピング（skillnamelist / supportAbilist）に合わせる。
3. `imageURL` をリモートURLに書き換えない。常に `./imgs/...` または `./charaimgs/...`。
4. 数値フィールドを文字列にしたり、必須キーを欠落させたりしない。
