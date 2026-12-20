import type {
  AdditionalAbilityRules,
  AgentRecord,
  BetaDiffRecord,
  WEngineRecord,
} from "../types/zzz";

type RawRecord = Record<string, unknown>;

function normalizeRarity(value: unknown): AgentRecord["rarity"] {
  if (typeof value === "string") {
    const upper = value.trim().toUpperCase();
    if (upper === "S" || upper === "A" || upper === "B" || upper === "C") {
      return upper;
    }
  }
  if (typeof value === "number") {
    if (value >= 4) return "S";
    if (value === 3) return "A";
    if (value === 2) return "B";
  }
  return "A";
}

function asStringArray(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  return value.filter((item): item is string => typeof item === "string" && item.trim().length > 0);
}

function normalizeRules(raw: RawRecord): AdditionalAbilityRules {
  const src =
    (raw.additionalAbilityRules as RawRecord | undefined) ??
    (raw.additional_ability_rules as RawRecord | undefined) ??
    {};

  return {
    sameFaction: Boolean(src.sameFaction ?? src.same_faction ?? false),
    attributes: asStringArray(src.attributes),
    specialties: asStringArray(src.specialties),
  };
}

/** Normalizes camelCase web records and snake_case zzz-etl JSON records into AgentRecord entries. */
export function normalizeAgents(input: unknown): AgentRecord[] {
  if (!Array.isArray(input)) return [];
  const result: AgentRecord[] = [];
  for (const item of input) {
    if (!item || typeof item !== "object") continue;
    const raw = item as RawRecord;
    const id = String(raw.id ?? "").trim();
    const name = String(raw.name ?? "").trim();
    if (!id || !name) continue;

    result.push({
      id,
      name,
      rarity: normalizeRarity(raw.rarity ?? raw.rank),
      element: String(raw.element ?? "").trim() || "Físico",
      specialty: String(raw.specialty ?? raw.hit_type ?? "").trim() || "Atacante",
      faction: String(raw.faction ?? "").trim() || "New Eridu",
      accentColor: typeof (raw.accentColor ?? raw.accent_color) === "string"
        ? String(raw.accentColor ?? raw.accent_color)
        : undefined,
      mindscapeColor: typeof (raw.mindscapeColor ?? raw.mindscape_color) === "string"
        ? String(raw.mindscapeColor ?? raw.mindscape_color)
        : undefined,
      iconUrl: (raw.iconUrl ?? raw.icon_url ?? null) as string | null,
      passiveEs: typeof (raw.passiveEs ?? raw.passive) === "string"
        ? String(raw.passiveEs ?? raw.passive)
        : undefined,
      recommendedWEngine: typeof raw.recommendedWEngine === "string" ? raw.recommendedWEngine : undefined,
      recommendedDiscs: typeof raw.recommendedDiscs === "string" ? raw.recommendedDiscs : undefined,
      additionalAbilityRules: normalizeRules(raw),
    });
  }
  return result;
}

/** Normalizes camelCase or snake_case W-Engine JSON exports from zzz-etl. */
export function normalizeWEngines(input: unknown): WEngineRecord[] {
  if (!Array.isArray(input)) return [];
  const result: WEngineRecord[] = [];
  for (const item of input) {
    if (!item || typeof item !== "object") continue;
    const raw = item as RawRecord;
    const id = String(raw.id ?? "").trim();
    const name = String(raw.name ?? "").trim();
    if (!id || !name) continue;

    const weaponType = raw.weapon_type as RawRecord | undefined;
    const specialty = String(raw.specialty ?? weaponType?.name ?? "Atacante").trim();
    const atkRaw = Number(raw.atkBase ?? raw.atk_base ?? 0);

    result.push({
      id,
      name,
      rarity: normalizeRarity(raw.rarity),
      specialty,
      atkBase: Number.isFinite(atkRaw) ? atkRaw : 0,
      secondaryStat: String(raw.secondaryStat ?? raw.secondary_stat ?? "").trim() || "ATQ %",
      effectEs: String(raw.effectEs ?? raw.effect ?? "").trim(),
      recommendedFor: asStringArray(raw.recommendedFor),
    });
  }
  return result;
}

/** Normalizes camelCase or snake_case BetaDiffRecord changelog entries from zzz-etl. */
export function normalizeBetaDiffs(input: unknown): BetaDiffRecord[] {
  if (!Array.isArray(input)) return [];
  const result: BetaDiffRecord[] = [];
  for (const item of input) {
    if (!item || typeof item !== "object") continue;
    const raw = item as RawRecord;
    const id = String(raw.id ?? "").trim();
    if (!id) continue;

    const oldVal = raw.oldValue ?? raw.old ?? "";
    const newVal = raw.newValue ?? raw.new ?? "";
    const formatVal = (val: unknown) =>
      typeof val === "string" ? val : JSON.stringify(val ?? "");

    result.push({
      id,
      entityName: String(raw.entityName ?? raw.entity_name ?? id).trim(),
      field: String(raw.field ?? "value").trim(),
      oldValue: formatVal(oldVal),
      newValue: formatVal(newVal),
      versionFrom: String(raw.versionFrom ?? raw.version_from ?? "prev").trim(),
      versionTo: String(raw.versionTo ?? raw.version_to ?? "beta").trim(),
      severity:
        raw.severity === "breaking" || raw.severity === "warning" || raw.severity === "info"
          ? raw.severity
          : "info",
    });
  }
  return result;
}
