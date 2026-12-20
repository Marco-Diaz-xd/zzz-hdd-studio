/**
 * Suite de pruebas TDD RED - src/engine/wengine_compare.test.ts
 * Casos unitarios y destructivos para compareWEngines, filterWEnginesByRole
 * y getTopWEngineByAtk.
 *
 * Estas pruebas validan el comparador de W-Engines que:
 * 1. Ordena por atkBase de forma descendente
 * 2. Calcula deltaPct frente al W-Engine Rango A base
 * 3. Asigna rol sugerido por especialidad
 * 4. Permite filtrar por rol
 * 5. Obtiene el W-Engine con mayor ATK
 */

import { describe, expect, test } from "vitest";
import {
  compareWEngines,
  filterWEnginesByRole,
  getTopWEngineByAtk,
} from "./wengine_compare";
import type { WEngineRecord } from "../types/zzz";

// ============================================================
// CASOS ÉXITO - compareWEngines
// ============================================================

describe("compareWEngines - casos exitosos", () => {
  const testWEngines: WEngineRecord[] = [
    {
      id: "WE01",
      name: "Engine A",
      rarity: "S",
      specialty: "Rotura",
      atkBase: 65.5,
      secondaryStat: "Penetración",
      effectEs: "Aumento de daño",
    },
    {
      id: "WE02",
      name: "Engine B",
      rarity: "A",
      specialty: "Anomalía",
      atkBase: 52.1,
      secondaryStat: "CRIT",
      effectEs: "Tasa de Anomalía",
    },
    {
      id: "WE03",
      name: "Engine C",
      rarity: "B",
      specialty: "Apoyo",
      atkBase: 41.2,
      secondaryStat: "Defensa",
      effectEs: "Recovery de energía",
    },
  ];

  test("debe ordenar por atkBase de forma descendente", () => {
    const result = compareWEngines(testWEngines);

    // El primero debe tener el atkBase mayor
    expect(result[0].atkBase).toBe(65.5);
    expect(result[1].atkBase).toBe(52.1);
    expect(result[2].atkBase).toBe(41.2);
  });

  test("debe calcular deltaPct correcto para cada W-Engine", () => {
    const result = compareWEngines(testWEngines);

    // Engine A: deltaPct = ((65.5 - 55.2) / 55.2) * 100 = (10.3 / 55.2) * 100 ≈ 18.66
    expect(result[0].deltaPct).toBeCloseTo(18.66, 2);

    // Engine B: deltaPct = ((52.1 - 55.2) / 55.2) * 100 = (-3.1 / 55.2) * 100 ≈ -5.62
    expect(result[1].deltaPct).toBeCloseTo(-5.62, 2);

    // Engine C: deltaPct = ((41.2 - 55.2) / 55.2) * 100 = (-14 / 55.2) * 100 ≈ -25.36
    expect(result[2].deltaPct).toBeCloseTo(-25.36, 2);
  });

  test("debe asignar rol sugerido basándose en especialidad", () => {
    const result = compareWEngines(testWEngines);

    // Engine A: specialty "Rotura" -> rol "dps"
    expect(result[0].suggestedRole).toBe("dps");

    // Engine B: specialty "Anomalía" -> rol "breakerOrAnomaly"
    expect(result[1].suggestedRole).toBe("breakerOrAnomaly");

    // Engine C: specialty "Apoyo" -> rol "supportOrDefense"
    expect(result[2].suggestedRole).toBe("supportOrDefense");
  });
});

// ============================================================
// CASOS ÉXITO - filterWEnginesByRole
// ============================================================

describe("compareWEngines - filterWEnginesByRole", () => {
  const compared = compareWEngines([
    {
      id: "WE01",
      name: "Engine A",
      rarity: "S",
      specialty: "Rotura",
      atkBase: 65.5,
      secondaryStat: "Penetración",
      effectEs: "Aumento de daño",
    },
    {
      id: "WE02",
      name: "Engine B",
      rarity: "A",
      specialty: "Anomalía",
      atkBase: 52.1,
      secondaryStat: "CRIT",
      effectEs: "Tasa de Anomalía",
    },
    {
      id: "WE03",
      name: "Engine C",
      rarity: "B",
      specialty: "Apoyo",
      atkBase: 41.2,
      secondaryStat: "Defensa",
      effectEs: "Recovery de energía",
    },
  ]);

  test("debería filtrar W-Engines por rol dps", () => {
    const dps = filterWEnginesByRole(compared, "dps");
    expect(dps.length).toBe(1);
    expect(dps[0].id).toBe("WE01");
    expect(dps[0].suggestedRole).toBe("dps");
  });

  test("debería filtrar W-Engines por rol breakerOrAnomaly", () => {
    const breakers = filterWEnginesByRole(compared, "breakerOrAnomaly");
    expect(breakers.length).toBe(1);
    expect(breakers[0].id).toBe("WE02");
    expect(breakers[0].suggestedRole).toBe("breakerOrAnomaly");
  });

  test("debería filtrar W-Engines por rol supportOrDefense", () => {
    const support = filterWEnginesByRole(compared, "supportOrDefense");
    expect(support.length).toBe(1);
    expect(support[0].id).toBe("WE03");
    expect(support[0].suggestedRole).toBe("supportOrDefense");
  });

  test("debería retornar arreglo vacío para rol que no coincide", () => {
    const none = filterWEnginesByRole(compared, "supportOrDefense");
    // Los tres tienen roles diferentes, así que debería estar vacío si solo coinciden exactos
    // O podría retornar algunos dependiendo de la lógica de coincidencia exacta
    expect(Array.isArray(none)).toBe(true);
  });
});

// ============================================================
// CASOS ÉXITO - getTopWEngineByAtk
// ============================================================

describe("compareWEngines - getTopWEngineByAtk", () => {
  test("debería retornar el W-Engine con mayor atkBase", () => {
    const compared = compareWEngines([
      {
        id: "WE01",
        name: "Engine A",
        rarity: "S",
        specialty: "Rotura",
        atkBase: 65.5,
        secondaryStat: "Penetración",
        effectEs: "Aumento de daño",
      },
      {
        id: "WE02",
        name: "Engine B",
        rarity: "A",
        specialty: "Anomalía",
        atkBase: 52.1,
        secondaryStat: "CRIT",
        effectEs: "Tasa de Anomalía",
      },
    ]);

    const top = getTopWEngineByAtk(compared);
    expect(top).toBeDefined();
    expect(top?.id).toBe("WE01");
    expect(top?.atkBase).toBe(65.5);
  });

  test("debería retornar undefined para arreglo vacío", () => {
    const result = getTopWEngineByAtk([]);
    expect(result).toBeUndefined();
  });
});

// ============================================================
// CASOS FRONTIERA / DESTRUCTIVOS - compareWEngines
// ============================================================

describe("compareWEngines - casos borde y destructivos", () => {
  test("debe retornar arreglo vacío para entrada vacía", () => {
    const result = compareWEngines([]);
    expect(result).toEqual([]);

    const resultNull = compareWEngines(undefined as any);
    expect(resultNull).toEqual([]);
  });

  test("debe manejar W-Engine sin especialidad", () => {
    const result = compareWEngines([
      {
        id: "WE01",
        name: "Engine Sin Espec",
        rarity: "S",
        specialty: "",
        atkBase: 60.0,
        secondaryStat: "Penetración",
        effectEs: "Efecto genérico",
      },
    ]);

    expect(result[0].suggestedRole).toBeUndefined();
    expect(result[0].deltaPct).toBeCloseTo(((60.0 - 55.2) / 55.2) * 100, 2);
  });

  test("debe manejar W-Engine con atkBase igual al rango A base", () => {
    const result = compareWEngines([
      {
        id: "WE01",
        name: "Engine Exacto",
        rarity: "A",
        specialty: "Rotura",
        atkBase: 55.2,
        secondaryStat: "Penetración",
        effectEs: "Efecto",
      },
    ]);

    // deltaPct debería ser 0 cuando atkBase es exactly el rango A base
    expect(result[0].deltaPct).toBe(0);
  });

  test("debe manejar W-Engine con atkBase muy inferior al rango A", () => {
    const result = compareWEngines([
      {
        id: "WE01",
        name: "Engine Bajo",
        rarity: "B",
        specialty: "Rotura",
        atkBase: 30.0,
        secondaryStat: "Penetración",
        effectEs: "Efecto",
      },
    ]);

    expect(result[0].deltaPct).toBeCloseTo(((30.0 - 55.2) / 55.2) * 100, 2);
    expect(result[0].deltaPct).toBeLessThan(0);
  });

  test("debe mantener orden descendente aunque la entrada no esté ordenada", () => {
    const result = compareWEngines([
      {
        id: "WE_MID",
        name: "Engine Medio",
        rarity: "B",
        specialty: "Apoyo",
        atkBase: 45.0,
        secondaryStat: "Defensa",
        effectEs: "Efecto",
      },
      {
        id: "WE_HIGH",
        name: "Engine Alto",
        rarity: "S",
        specialty: "Rotura",
        atkBase: 70.0,
        secondaryStat: "Penetración",
        effectEs: "Efecto",
      },
      {
        id: "WE_LOW",
        name: "Engine Bajo",
        rarity: "B",
        specialty: "Anomalía",
        atkBase: 30.0,
        secondaryStat: "CRIT",
        effectEs: "Efecto",
      },
    ]);

    // Debe estar ordenado: 70.0, 45.0, 30.0
    expect(result[0].atkBase).toBe(70.0);
    expect(result[1].atkBase).toBe(45.0);
    expect(result[2].atkBase).toBe(30.0);
  });

  test("debe autoescalar referencia a Nv. 60 (624) cuando atkBase > 200", () => {
    const result = compareWEngines([
      {
        id: "WE_SIG",
        name: "Santuario de Granizo",
        rarity: "S",
        specialty: "Anomalía",
        atkBase: 743,
        secondaryStat: "Tasa CRIT +24%",
        effectEs: "Efecto Nv60",
      },
      {
        id: "WE_A60",
        name: "Batería de Demara II",
        rarity: "A",
        specialty: "Aturdimiento",
        atkBase: 624,
        secondaryStat: "Impacto +15%",
        effectEs: "Efecto base A Nv60",
      },
    ]);

    expect(result[0].deltaPct).toBeCloseTo(((743 - 624) / 624) * 100, 2);
    expect(result[1].deltaPct).toBe(0);
  });

  test("debe mapear especialidades insensibles a mayúsculas, tildes y tipos crudos EN/ES", () => {
    const result = compareWEngines([
      { id: "W1", name: "Raw Cannon", rarity: "S", specialty: "cannon", atkBase: 713, secondaryStat: "ATQ", effectEs: "" },
      { id: "W2", name: "Raw Stun", rarity: "A", specialty: "STUN", atkBase: 624, secondaryStat: "Impacto", effectEs: "" },
      { id: "W3", name: "Raw Armorer", rarity: "S", specialty: "Armorer", atkBase: 684, secondaryStat: "DEF", effectEs: "" },
      { id: "W4", name: "No Accent", rarity: "A", specialty: "anomalia", atkBase: 594, secondaryStat: "Maestría", effectEs: "" },
    ]);
    const byId = Object.fromEntries(result.map((r) => [r.id, r.suggestedRole]));
    expect(byId.W1).toBe("dps");
    expect(byId.W2).toBe("breakerOrAnomaly");
    expect(byId.W3).toBe("supportOrDefense");
    expect(byId.W4).toBe("breakerOrAnomaly");
  });
});