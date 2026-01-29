# カウンターダメージ計算式 実装設計

**作成日**: 2026/01/29  
**目的**: カウンターダメージ計算式の実装設計を定義

## 1. 仕様（gbf.wiki, Damage Formula/Detailed Damage Formula）

```
Counterattack Damage = Normal Damage × (1 + Counter multiplier)
```

**詳細**:
- 通常攻撃ダメージを基に計算される（Base Damage を使用）
- カウンター倍率（Counter multiplier）はスキル説明に記載されているパーセンテージ値
- 通常攻撃と同様にダメージ減衰が適用される
- 技巧スキルが適用される（有利属性でのカウンター攻撃時にダメージ上昇）

## 2. 実装方針

### 2.1 関数設計

**新規関数**: `calcCounterDamage`

```javascript
module.exports.calcCounterDamage = function (
    normalDamage,           // 通常攻撃ダメージ（calcDamage の結果）
    counterMultiplier,      // カウンター倍率（例: 0.5 = 50%）
    limitValues            // 減衰値（normalDamageLimitValues を使用）
) {
    // カウンター倍率を適用
    var counterDamage = normalDamage * (1.0 + counterMultiplier);
    
    // 減衰処理（通常攻撃と同じ）
    var overedDamage = 0.0;
    for (const [limitValue, limitRatio] of limitValues) {
        if (counterDamage > limitValue) {
            overedDamage += limitRatio * (counterDamage - limitValue);
            counterDamage = limitValue;
        }
    }
    
    return counterDamage + overedDamage;
};
```

### 2.2 呼び出し箇所

- `calcOneCombination` 関数内で、通常攻撃ダメージ計算後にカウンターダメージを計算
- カウンター発動条件の判定が必要（スキル説明に基づく）

### 2.3 データ構造

**カウンター倍率の取得方法**:
- キャラクタースキルの説明から取得（現時点では手動入力 or データベース化が必要）
- 武器スキル「マグナ不可侵」などもカウンター関連だが、実装されていない（`global_logic.js:2167`）

**カウンター発動条件**:
- スキル説明に基づく（例: 「被ダメージ時」「特定条件で」など）
- 現時点では発動条件の判定ロジックも必要

## 3. 実装手順

1. **`calcCounterDamage` 関数の実装** (`src/global_logic.js`)
   - `calcDamage` の結果を基に、カウンター倍率を適用
   - 減衰処理は通常攻撃と同じ（`normalDamageLimitValues` を使用）

2. **呼び出し箇所の追加** (`src/global_logic.js` の `calcOneCombination` 関数内)
   - 通常攻撃ダメージ計算後にカウンター発動条件を判定
   - 条件を満たす場合、`calcCounterDamage` を呼び出し

3. **カウンター倍率データの整備**
   - キャラクタースキルのカウンター倍率をデータベース化（`charaData.json` に追加？）
   - または、プロファイル設定で手動入力可能にする

4. **テストの追加** (`src/global_logic.test.js`)
   - カウンター倍率の適用テスト
   - 減衰処理のテスト

## 4. 注意事項

- **カウンター発動条件の判定**: 現時点では発動条件の判定ロジックが不明確。スキル説明に基づく実装が必要。
- **技巧スキルの適用**: 有利属性でのカウンター攻撃時に技巧スキルが適用される。`criticalRatio` の扱いを確認する必要がある。
- **データベース化**: カウンター倍率を手動入力するか、データベース化するかは要検討。

## 5. 参考情報

- gbf.wiki, Damage Formula/Detailed Damage Formula (2024更新)
- `src/global_logic.js:2167` - マグナ不可侵スキルのコメント「not implement Counter」
- `src/global_logic.js:252` - `calcDamage` 関数（通常攻撃ダメージ計算）
