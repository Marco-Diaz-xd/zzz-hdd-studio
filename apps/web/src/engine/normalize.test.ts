import { describe, expect, it } from "vitest";
import { normalizeAgents, normalizeBetaDiffs, normalizeWEngines } from "../data/normalize";

describe("ETL JSON normalizers", () => {
  it("normalizes snake_case AgentRecord exported by zzz-etl sync", () => {
    const out = normalizeAgents([
      {
        id: "1011",
        name: "Anby",
        element: "Eléctrico",
        faction: "Liebres Astutas",
        rarity: 3,
        specialty: "Aturdimiento",
        passive: "Pasiva en español",
        accent_color: "#AECE32",
        mindscape_color: "#DCFA22",
        icon_url: null,
        additional_ability_rules: {
          same_faction: true,
          attributes: ["Eléctrico"],
          specialties: ["Atacante"],
        },
      },
    ]);

    expect(out).toHaveLength(1);
    expect(out[0].rarity).toBe("A");
    expect(out[0].accentColor).toBe("#AECE32");
    expect(out[0].passiveEs).toBe("Pasiva en español");
    expect(out[0].additionalAbilityRules.sameFaction).toBe(true);
    expect(out[0].additionalAbilityRules.specialties).toEqual(["Atacante"]);
  });

  it("normalizes snake_case WEngineRecord and BetaDiffRecord exports", () => {
    const we = normalizeWEngines([
      {
        id: "WE01",
        name: "Test Engine",
        weapon_type: { name: "Aturdimiento" },
        rarity: 4,
        atk_base: 48.5,
        secondary_stat: "Impacto",
        effect: "Efecto ES",
      },
    ]);
    expect(we[0].rarity).toBe("S");
    expect(we[0].specialty).toBe("Aturdimiento");
    expect(we[0].atkBase).toBe(48.5);
    expect(we[0].effectEs).toBe("Efecto ES");

    const diffs = normalizeBetaDiffs([
      {
        id: "1091",
        field: "passive",
        old: "40%",
        new: "55%",
        version_from: "2.7.0",
        version_to: "2.8.0-beta",
      },
    ]);
    expect(diffs[0].entityName).toBe("1091");
    expect(diffs[0].oldValue).toBe("40%");
    expect(diffs[0].newValue).toBe("55%");
    expect(diffs[0].versionTo).toBe("2.8.0-beta");
  });
});
