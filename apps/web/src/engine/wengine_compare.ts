/**
 * Comparador de W-Engines - src/engine/wengine_compare.ts
 * Compara ATK base, stat secundario, efecto y calcula delta porcentual
 * frente al W-Engine Rango A base, resaltando recomendaciones por rol.
 */

import type { WEngineRecord } from "../types/zzz";

const WENGINE_RANGO_A_BASE = 55.2; // ATK base tipica de un W-Engine Rango A (Nv. 1)
const WENGINE_RANGO_A_BASE_LV60 = 624; // ATK base estandar de un W-Engine Rango A (Nv. 60)

export type WEngineRole = "dps" | "breakerOrAnomaly" | "supportOrDefense";

const DEFAULT_SPECIALTY_ROLES: Record<WEngineRole, string[]> = {
  dps: ["rotura", "ruptura", "dano", "atacante", "attack", "rupture", "cannon", "dps"],
  breakerOrAnomaly: ["anomalia", "quebraque", "aturdimiento", "stun", "anomaly", "breaker"],
  supportOrDefense: ["apoyo", "defensa", "soporte", "auxiliar", "support", "defense", "armorer", "armero"],
};

function normalizeToken(value: string): string {
  return value
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");
}

function determinarRolPorEspecialidad(specialty: string): WEngineRole | undefined {
  if (!specialty) return undefined;
  const target = normalizeToken(specialty);
  if (!target) return undefined;

  for (const [role, specialties] of Object.entries(DEFAULT_SPECIALTY_ROLES) as [WEngineRole, string[]][]) {
    if (specialties.includes(target)) {
      return role;
    }
  }
  return undefined;
}

export function compareWEngines(
  wengines: WEngineRecord[],
  baseAtkOverride?: number
): Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }> {
  if (!wengines || wengines.length === 0) {
    return [];
  }

  const sorted = [...wengines].sort((a, b) => b.atkBase - a.atkBase);
  const maxAtk = sorted[0]?.atkBase ?? 0;
  const referenceBaseAtk =
    baseAtkOverride ?? (maxAtk > 200 ? WENGINE_RANGO_A_BASE_LV60 : WENGINE_RANGO_A_BASE);

  return sorted.map((we) => {
    const deltaPct = ((we.atkBase - referenceBaseAtk) / referenceBaseAtk) * 100;
    const suggestedRole = determinarRolPorEspecialidad(we.specialty);

    return {
      ...we,
      deltaPct: Math.round(deltaPct * 100) / 100,
      ...(suggestedRole && { suggestedRole }),
    };
  });
}

export function filterWEnginesByRole(
  wengines: Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }>,
  role: WEngineRole
): Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }> {
  return wengines.filter((we) => we.suggestedRole === role);
}

export function getTopWEngineByAtk(
  wengines: Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }>
): (WEngineRecord & { deltaPct: number; suggestedRole?: string }) | undefined {
  if (wengines.length === 0) return undefined;
  return wengines.reduce((top, current) =>
    current.atkBase > top.atkBase ? current : top
  );
}

export default { compareWEngines, filterWEnginesByRole, getTopWEngineByAtk };
