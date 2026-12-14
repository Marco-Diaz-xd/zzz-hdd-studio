/**
 * Comparador de W-Engines - src/engine/wengine_compare.ts
 * Compara ATK base, stat secundario, efecto y calcula delta porcentual
 * frente al W-Engine Rango A base, resaltando recomendaciones por rol.
 *
 * Reglas:
 * 1. Ordenar por atkBase de forma descendente
 * 2. Calcular deltaPct = ((atkBase - atkBaseRangoA) / atkBaseRangoA) * 100
 * 3. Filtrar por especialidad (solo mostrar las que coinciden con el rol)
 * 4. Identificar el W-Engine Rango A base para cálculo de referencia
 */

import type { WEngineRecord } from "../types/zzz";

/** Rangos de W-Engine para referencia de cálculo deltaPct */
const WENGINE_RANGO_A_BASE = 55.2; // ATK base típica de un W-Engine Rango A (Nv. 1)
const WENGINE_RANGO_A_BASE_LV60 = 624; // ATK base estándar de un W-Engine Rango A (Nv. 60)

/** Mapeo de especialidades a roles para filtrado */
type SpecialtyRoleMap = {
  dps: string[];
  breakerOrAnomaly: string[];
  supportOrDefense: string[];
};

/** Roles por defecto según especialidad */
const DEFAULT_SPECIALTY_ROLES: SpecialtyRoleMap = {
  dps: ["Rotura", "Daño", "Atacante", "Attack", "Rupture"],
  breakerOrAnomaly: ["Anomalía", "Quebraque", "Aturdimiento", "Stun", "Anomaly"],
  supportOrDefense: ["Apoyo", "Defensa", "Soporte", "Auxiliar", "Support", "Defense"],
};

/**
 * Compara un conjunto de W-Engines y retorna un reordered array
 * con cálculo de deltaPct y recomendaciones por rol.
 *
 * @param wengines - Arreglo de objetos WEngineRecord a comparar
 * @returns Arreglo de WEngineRecord enriquecido con deltaPct y rol sugerido
 */
export function compareWEngines(
  wengines: WEngineRecord[],
  baseAtkOverride?: number
): Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }> {
  if (!wengines || wengines.length === 0) {
    return [];
  }

  // 1. Ordenar por atkBase de forma descendente
  const sorted = [...wengines].sort(
    (a, b) => b.atkBase - a.atkBase
  );

  // Detectar escala (Nv. 1 vs Nv. 60) para no distorsionar deltaPct en datasets completos
  const maxAtk = sorted[0]?.atkBase ?? 0;
  const referenceBaseAtk =
    baseAtkOverride ?? (maxAtk > 200 ? WENGINE_RANGO_A_BASE_LV60 : WENGINE_RANGO_A_BASE);

  // 2. Para cada W-Engine, calcular deltaPct frente al Rango A base
  const result = sorted.map((we) => {
    const deltaPct = ((we.atkBase - referenceBaseAtk) / referenceBaseAtk) * 100;

    // 3. Determinar rol sugerido basándose en la especialidad
    const suggestedRole = determinarRolPorEspecialidad(we.specialty);

    // 4. Retornar enriquecido
    return {
      ...we,
      deltaPct: Math.round(deltaPct * 100) / 100, // Redondear a 2 decimales
      ...(suggestedRole && { suggestedRole }),
    };
  });

  return result;
}

/**
 * Determina el rol sugerido basándose en la especialidad del W-Engine.
 *
 * @param specialty - Especialidad del W-Engine
 * @returns Nombre del rol sugerido o undefined si no hay coincidencia
 */
function determinarRolPorEspecialidad(
  specialty: string
): string | undefined {
  if (!specialty) return undefined;

  // Buscar en el mapa de especialidades a roles
  const entries = Object.entries(DEFAULT_SPECIALTY_ROLES) as [
    string,
    string[]
  ][];

  for (const [role, specialties] of entries) {
    if (specialties.includes(specialty)) {
      return role;
    }
  }

  return undefined;
}

/**
 * Filtra los W-Engines por rol especializado.
 *
 * @param wengines - Arreglo de WEngineRecord ya comparados
 * @param role - Rol por el cual filtrar ('dps', 'breakerOrAnomaly', 'supportOrDefense')
 * @returns W-Engines que coinciden con el rol especificado
 */
export function filterWEnginesByRole(
  wengines: Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }>,
  role: "dps" | "breakerOrAnomaly" | "supportOrDefense"
): Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }> {
  return wengines.filter((we) => we.suggestedRole === role);
}

/**
 * Obtiene el W-Engine con el mayor atkBase del conjunto.
 *
 * @param wengines - Arreglo de WEngineRecord comparados
 * @returns El W-Engine con mayor atkBase o undefined si el arreglo está vacío
 */
export function getTopWEngineByAtk(
  wengines: Array<WEngineRecord & { deltaPct: number; suggestedRole?: string }>
): WEngineRecord & { deltaPct: number; suggestedRole?: string } | undefined {
  if (wengines.length === 0) return undefined;

  return wengines.reduce((top, current) =>
    current.atkBase > top.atkBase ? current : top
  );
}

export default { compareWEngines, filterWEnginesByRole, getTopWEngineByAtk };