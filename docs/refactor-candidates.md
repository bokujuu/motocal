# リファクタ候補一覧

**作成日**: 2026/01/29  
**目的**: メンテナンス性向上のため、非効率・メンテ性の低い構造を洗い出し、優先度付きで記録する。画像取得改修や `global_logic.js` の本改修と衝突しない範囲で実施可能なものを記載する。

## 1. テストカバレッジ

### テストあり
- `global_logic.test.js`
- `template.test.js`
- `skill_filter.test.js`
- `support_filter.test.js`
- `support.test.js`
- `supplemental.test.js`
- `epic.test.js`

### テストなし（リファクタ時にテスト追加を推奨）
- `global_const.js`（定数のみのため単体テストは任意）
- `supplemental.js` 以外の `chara.js`, `summon.js`, `content.js`, `result.js`, `chart.js`, `armlist.js`, `simulator.js`, `profile.js`, `translate.js`, `howto.js`, `notice.js`, `advertisement.js`, `awakening.js`, `gridp.js`, `components.js`, `secret_consts.js`, `calculate_result_worker.js`, `changelog.js`

**推奨**: 新規実装（アビリティ/カウンター/大ダメ減衰など）を行う際は、対応するテストを `*.test.js` に追加する。

## 2. 巨大ファイル・長大関数

- **`global_logic.js`**: 約3900行。`calcOneCombination` から `calcBasedOneSummon` までの一連の計算、`addSkilldataToTotals`、`treatSupportAbility`、`generateHaisuiData`、`generateSimulationData` などが1ファイルに集約されている。
  - **リファクタ方針**: 分割する場合は「計算コア」「サポート能力適用」「結果生成」など責務ごとにモジュール分割を検討。**画像取得改修や減衰/与ダメUP改修とは別タスクとして計画すること。**

## 3. マジックナンバー・定数分散

- **`global_logic.js` 内**: 防御固有値 10、奥義ゲージ 100、各種倍率（37, 22, 10 等）が関数内に直書きされている箇所あり。`global_const.js` に寄せることで意図の明示と変更箇所の一元化が可能。
- **`global_const.js`**: `BASE_LIMIT_VALUES` はコメントで通過率である旨を明記済み。数値そのものはWikiと整合。

**推奨**: 新規で定数を増やす場合は `global_const.js` に定義し、名前で意味が分かるようにする。

## 4. 重複パターン

- **`(1.0 - enemyResistance)`**: 通常攻撃・奥義・チェインバースト・与ダメージ上昇の各所で同形の乗算が繰り返されている。共通化する場合は「敵耐性適用」用の小さなユーティリティ関数にまとめる余地あり（変更時はテストで挙動一致を確認すること）。
- **召喚ループ**: `for (var i = 0; i < summon.length; i++)` と `calcBasedOneSummon(i, ...)` のパターンが複数箇所に存在。ロジック変更時は一貫して同じループ形状を保つと可読性が上がる。

## 5. ドキュメント・コメント

- **howto.js**: チェインバースト説明を「未サポート」から「計算に含まれる」に更新済み（2026/01/29）。
- **減衰**: `BASE_LIMIT_VALUES` に通過率・区間のコメントを追記済み。必要に応じて `docs/investigation-results.md` の表を参照。

## 6. 実施優先度（待機時間に実施可能なもの）

| 優先度 | 内容 | 衝突リスク | 備考 |
|--------|------|------------|------|
| 高 | 定数・コメントの明文化（`global_const.js`） | 低 | 通過率・区間コメントは済。他定数の説明追加は任意。 |
| 高 | howto.js の説明文更新 | 低 | チェインバーストは済。 |
| 中 | 調査結果の docs への追記 | 低 | 追加調査結果（8.5）、todo-list の「調査が必要な項目」は済。 |
| 中 | 新規実装時のテスト追加 | 中 | アビリティ/カウンター/大ダメ減衰を実装する際に実施。 |
| 低 | `global_logic.js` の定数抽出（マジックナンバー→定数） | 中 | `global_logic.js` を触るため、画像取得改修と時期をずらすと安全。 |
| 低 | `global_logic.js` のモジュール分割 | 高 | 大規模変更のため別計画で。 |

## 更新履歴

- 2026/01/29: 初版作成（テスト一覧、巨大ファイル、マジックナンバー、重複パターン、実施優先度を記載）
