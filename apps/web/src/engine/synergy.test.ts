import { describe, expect, it } from "vitest";
import { evaluateTeam, suggestPartners } from "./synergy";
import { SAMPLE_AGENTS } from "../data/sampleRoster";
import type { AgentRecord } from "../types/zzz";

const anby = SAMPLE_AGENTS.find((a) => a.id === "1011")!;
const nicole = SAMPLE_AGENTS.find((a) => a.id === "1031")!;
const zhuYuan = SAMPLE_AGENTS.find((a) => a.id === "1241")!;

describe("evaluateTeam", () => {
  it("detects 3/3 active additional abilities across mixed faction+specialty rules", () => {
    const result = evaluateTeam([anby, nicole, zhuYuan]);
    expect(result.activeCount).toBe(3);
    expect(result.brokenAgents).toHaveLength(0);
    expect(result.members.every((m) => m.isAdditionalActive)).toBe(true);
    expect(result.roleCoverage).toEqual({
      dps: true,
      breakerOrAnomaly: true,
      supportOrDefense: true,
    });
  });

  it("flags exactly which member fails synergy and gives an actionable Spanish hint", () => {
    const soldier11: AgentRecord = {
      id: "1101",
      name: "Soldier 11",
      rarity: "S",
      element: "Fuego",
      specialty: "Atacante",
      faction: "Escuadrón Óbolo",
      additionalAbilityRules: {
        sameFaction: true,
        attributes: ["Fuego"],
        specialties: [],
      },
    };
    const result = evaluateTeam([anby, nicole, soldier11]);
    expect(result.activeCount).toBe(2);
    expect(result.brokenAgents.map((a) => a.id)).toEqual(["1101"]);
    expect(result.members[2].isAdditionalActive).toBe(false);
    expect(result.members[2].missingHint).toContain("Fuego");
  });

  it("throws on empty or >3 agent teams", () => {
    expect(() => evaluateTeam([])).toThrow();
    expect(() => evaluateTeam([anby, nicole, zhuYuan, anby])).toThrow();
  });
});

describe("suggestPartners", () => {
  it("suggests partners that complete 3/3 synergy and cover missing roles", () => {
    const suggestions = suggestPartners([anby, nicole], SAMPLE_AGENTS, 3);
    expect(suggestions.length).toBeGreaterThan(0);
    const ids = suggestions.map((s) => s.id);
    expect(ids).toContain("1241");
  });
});
