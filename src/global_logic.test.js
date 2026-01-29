const {
    getTypeBonus,
    calcDefenseDebuff,
    calcDamage,
    calcLBHaisuiValue,
    calcLBKonshinValue,
    isDarkOpus,
    calcOugiFixedDamage,
    sum,
    filterCombinations,
    _initLimitValues,
    _calcSummedAttack,
} = require('./global_logic.js');
const {BASE_LIMIT_VALUES} = require('./global_const.js');

describe('#getTypeBonus', () => {
    test('when self element and enemy element is not set, type bonus is 1', () => {
        expect(getTypeBonus(undefined, undefined)).toBe(1)
    });
});


describe('#calcDefenseDebuff', () => {
    test('when enemyDefense and defenseDebuff is not set, defense is 10', () => {
        expect(calcDefenseDebuff(undefined, undefined)).toBe(10);
    });

    test('when enemyDefense is not set, the default value is 10', () => {
        expect(calcDefenseDebuff(undefined, 0)).toBe(10);
        expect(calcDefenseDebuff(undefined, 50)).toBe(5);
    });

    test('when defenseDebuff is not set, the default value is 0', () => {
        expect(calcDefenseDebuff(10, undefined)).toBe(10);
        expect(calcDefenseDebuff(20, undefined)).toBe(20);
    });

    test('when defenseDebuff was negative numbers, defense is up', () => {
        expect(calcDefenseDebuff(10, -50)).toBe(15);
    });

    test('when defense debuff is over 100, defense is 1', () => {
        expect(calcDefenseDebuff(10, 100)).toBe(1);
    });
});

describe('#calcDamage (attenuation pass-through rates)', () => {
    const def = 10.0;
    const limitValues = BASE_LIMIT_VALUES.normalDamage;

    test('normalDamage: pass-through rates are applied per threshold', () => {
        const damage = calcDamage(
            10000000, // summedAttack
            1.0, 1.0, def, 0.0, 0.0, 0.0, 0.0,
            limitValues,
        );
        // base: ceil(10,000,000 / 10) = 1,000,000
        // >600k: +0.01*(400k)=4k, clamp to 600k
        // >500k: +0.05*(100k)=5k, clamp to 500k
        // >400k: +0.60*(100k)=60k, clamp to 400k
        // >300k: +0.80*(100k)=80k, clamp to 300k
        // total = 300k + 149k = 449k
        expect(damage).toBe(449000);
    });

    // Document interval boundaries (0-300k: 100%, 300-400k: 80%, 400-500k: 60%, 500-600k: 5%, 600k+: 1%)
    test('normalDamage: at 300k base damage, result is 300k (no excess over first threshold)', () => {
        const damage = calcDamage(3000000, 1.0, 1.0, def, 0.0, 0.0, 0.0, 0.0, limitValues);
        expect(damage).toBe(300000);
    });
    test('normalDamage: 301k base → 300k + 0.80*1k = 300800 (80% pass-through in 300-400k band)', () => {
        const damage = calcDamage(3010000, 1.0, 1.0, def, 0.0, 0.0, 0.0, 0.0, limitValues);
        expect(damage).toBe(300800);
    });
    // Interval boundaries: 0-300k 100%, 300-400k 80%, 400-500k 60%, 500-600k 5%, 600k+ 1%
    test('normalDamage: 400k base → 300k + 0.80*100k = 380k (300-400k band 80%)', () => {
        const damage = calcDamage(4000000, 1.0, 1.0, def, 0.0, 0.0, 0.0, 0.0, limitValues);
        expect(damage).toBe(380000);
    });
    test('normalDamage: 401k base → 300k + 0.60*1k + 80k = 380600 (60% in 400-500k band, then 80% of 400k-300k)', () => {
        const damage = calcDamage(4010000, 1.0, 1.0, def, 0.0, 0.0, 0.0, 0.0, limitValues);
        expect(damage).toBe(380600);
    });
    test('normalDamage: 500k base → 300k + 80k + 60k = 440k (300-400k 80%, 400-500k 60%)', () => {
        const damage = calcDamage(5000000, 1.0, 1.0, def, 0.0, 0.0, 0.0, 0.0, limitValues);
        expect(damage).toBe(440000);
    });
    test('normalDamage: 501k base → 440k + 0.05*1k = 440050 (5% band for 1k over 500k)', () => {
        const damage = calcDamage(5010000, 1.0, 1.0, def, 0.0, 0.0, 0.0, 0.0, limitValues);
        expect(damage).toBe(440050);
    });
});

describe('#_calcSummedAttack (rounding for airship/crew)', () => {
    test('ceil steps are applied in the specified order', () => {
        const prof = {airshipBoost: 10, crewBoost: 10};
        expect(_calcSummedAttack(12345, prof)).toBe(14950);
    });

    test('missing boosts behave as 0%', () => {
        expect(_calcSummedAttack(12345, {})).toBe(12350);
        expect(_calcSummedAttack(12345, undefined)).toBe(12350);
    });
});

describe('#_initLimitValues', () => {
    test('returns same thresholds when limitUp is 1.0', () => {
        const base = BASE_LIMIT_VALUES.normalDamage;
        const result = _initLimitValues(1.0, base);
        expect(result).toEqual(base);
    });

    test('scales thresholds by limitUp, keeps pass-through rates unchanged', () => {
        const base = [[600000, 0.01], [300000, 0.80]];
        const result = _initLimitValues(1.2, base);
        expect(result[0]).toEqual([720000, 0.01]);
        expect(result[1]).toEqual([360000, 0.80]);
    });
});

describe('#calcLBHaisui', () => {
    const haisui = calcLBHaisuiValue;
    const konshin = calcLBKonshinValue;

    const exlbHaisuiMaxTable = [
        [0.5, 0.03],  // LB背水小
        [1, 0.05],
        [2, 0.06],
        [3, 0.075],
        [4, 0.09],
        [5, 0.10],
        [6, 0.11],
        [7, 0.12],
        [8, 0.125],
        [9, 0.1375],
        [10, 0.15],
    ];
    const exlbHaisuiMinTable = [0.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
    const exlbKonshinMaxTable = [
        [0.5, 0.03],  // LB渾身小
        [1, 0.03],
        [2, 0.04],
        [2.5, 0.045],  // LB渾身中
        [3, 0.05],
        [4, 0.06],
        [5, 0.07],
        [6, 0.08],
        [7, 0.09],
        [8, 0.10],
        [9, 0.11],
        [10, 0.12],
    ];
    const exlbKonshinMinTable = [
        [0.5, 0.01],  // LB渾身小
        [1, 0.01],
        [2, 0.01],
        [2.5, 0.015],  // LB渾身中
        [3, 0.02],
        [4, 0.02],
        [5, 0.03],
        [6, 0.03],
        [7, 0.03],
        [8, 0.04],
        [9, 0.04],
        [10, 0.04],
    ];

    test.each(exlbHaisuiMaxTable)('Haisui slv%d max is %d', (amount, expected) => {
        expect(haisui(amount, 0.0)).toBeCloseTo(expected);
    });

    test.each(exlbHaisuiMinTable)('Haisui slv%d min is 0.01 (until HP 75.1%)', (amount) => {
        expect(haisui(amount, 1.0)).toBeCloseTo(0.01);
        expect(haisui(amount, 0.751)).toBeCloseTo(0.01);
    });

    test.each(exlbKonshinMaxTable)('konshin slv%d max is %d', (amount, expected) => {
        expect(konshin(amount, 1.0)).toBeCloseTo(expected);
    });

    test.each(exlbKonshinMinTable)('konshin slv%d min is %d', (amount, expected) => {
        expect(konshin(amount, 0.0)).toBeCloseTo(expected);
    });

    test('illegal amount numbers throw errors', () => {
        expect(haisui(0, 0.0)).toBeCloseTo(0.0);
        expect(() => haisui(11, 0.0)).toThrow(/Invalid/);
        expect(konshin(0, 0.0)).toBeCloseTo(0.0);
        expect(() => konshin(11, 0.0)).toThrow(/Invalid/);
    });

    test.skip('illegal remainHP return ?', () => {
        // TODO: what illegal remainHP should return?
    });
});


describe('#isDarkOpus', () => {
    test('Checking Dark Opus arm', () => {
        expect(isDarkOpus({"name": "絶対否定の剣"})).toBeTruthy();
        expect(isDarkOpus({"name": "Sword of Renunciation"})).toBeTruthy();
        expect(isDarkOpus({"name": "永遠拒絶の槍"})).toBeTruthy();
        expect(isDarkOpus({"name": "Scythe of Repudiation"})).toBeTruthy();
        expect(isDarkOpus({"name": "Katana of Renunciation.Lvl185.Sl18+78"})).toBeTruthy();
        expect(isDarkOpus({"name": "永遠拒絶の杖Lv.26SLv.6+17"})).toBeTruthy();
    });

    test('Checking invalid arms', () => {
        expect(isDarkOpus(undefined)).toBeFalsy();
        expect(isDarkOpus({})).toBeFalsy();
        expect(isDarkOpus({"name": ""})).toBeFalsy();
        expect(isDarkOpus({"name": undefined})).toBeFalsy();
    });

    test('Checking non dark opus arms', () => {
        expect(isDarkOpus({"name": "Ultima Bow"})).toBeFalsy();
        expect(isDarkOpus({"name": "バハムートソード・フツルスLv.60SLv.4+13"})).toBeFalsy();
        expect(isDarkOpus({"name": "Katana of Repudiatio"})).toBeFalsy();
        expect(isDarkOpus({"name": "永遠拒絶大鎌"})).toBeFalsy();
        expect(isDarkOpus({"name": "Katana f Repudiation"})).toBeFalsy();
        expect(isDarkOpus({"name": "遠拒絶の太刀"})).toBeFalsy();
        expect(isDarkOpus({"name": "Staff of Repudition"})).toBeFalsy();
        expect(isDarkOpus({"name": "絶対力定の竪琴"})).toBeFalsy();
        expect(isDarkOpus({"name": "Staff of epudiation"})).toBeFalsy();
    });

});

describe('#calcOugiFixedDamage', () => {
    test('ougi fixed damage for Djeeta is 3000', () => {
        expect(calcOugiFixedDamage("Djeeta")).toBe(3000);
    });

    test('ougi fixed damage for others is 2000', () => {
        expect(calcOugiFixedDamage("test")).toBe(2000);
    });

    test('ougi fixed damage for empty key is 2000', () => {
        expect(calcOugiFixedDamage("")).toBe(2000);
    });
});

describe('#sum', () => {
    let testArray1 = [1, 2, 3, 4];
    let testArray2 = [-1, 0, 1, 0];
    let testArray3 = ['a', 'b', 'c', 'd'];

    test('Checking valid array totals', () => {
        expect(sum(testArray1)).toBe(10);
        expect(sum(testArray2)).toBe(0);
    });

    test('Checking invalid array totals', () => {
        expect(sum(testArray3)).toBeNaN();
    });
});

describe('#filterCombinations', () => {
    let testArray1 = [[0, 0, 0, 1]];
    let testArray2 = [[1, 1, 2, 3], [2, 1, 2, 2], [0, 3, 0, 3], [], [0, 0, 0, 0], [6, 0, 0, 1]];
    let result1 = [];
    let result2 = [[1, 1, 2, 3], [2, 1, 2, 2], [6, 0, 0, 1]];

    test('RuleMaxSize disabled', () => {
        expect(filterCombinations(testArray1, 2, false)).toStrictEqual(testArray1);
    });

    test('Filtering lower size combinations', () => {
        expect(filterCombinations(testArray1, 2, true)).toStrictEqual(result1);
        expect(filterCombinations(testArray2, 7, true)).toStrictEqual(result2);
    });
});

describe('#_initLimitValues', () => {
    // using "let" here for tests
    let testLimitValues = [];

    beforeAll(() => {
        testLimitValues = [[3000, 0.1], [2000, 0.5], [1000, 0.8]];
    });

    test('generate new limit values', () => {
        expect(_initLimitValues(2, testLimitValues)).toStrictEqual([[6000, 0.1], [4000, 0.5], [2000, 0.8]]);
        expect(_initLimitValues(1, testLimitValues)).toStrictEqual(testLimitValues); // Ok, nothing changed
        expect(_initLimitValues(1, testLimitValues)).not.toBe(testLimitValues); // No, not same instance
    });

    test('does not have side effect to the source array', () => {
        const copyValues = testLimitValues.slice(); // note: not deep copy
        const deepCopyValues = testLimitValues.map(value => value.slice());
        const limitValues = _initLimitValues(1.0, testLimitValues);

        testLimitValues[0][0] = null; // for side effect test

        expect(limitValues).not.toStrictEqual(testLimitValues);
        expect(limitValues).toStrictEqual([[3000, 0.1], [2000, 0.5], [1000, 0.8]]);

        // copyValues has side effect.
        expect(copyValues).toStrictEqual(testLimitValues);
        // deepCopyValues has no side effect.
        expect(deepCopyValues).not.toStrictEqual(testLimitValues);
    });
});
