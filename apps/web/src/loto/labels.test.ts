import { describe, expect, test } from "bun:test";

import { drawDate, gridSummary, matchSummary, rankLabel, rankTone } from "./labels";

describe("rankLabel", () => {
  test("a winning grid shows its rank", () => {
    expect(rankLabel(1)).toBe("Rang 1");
    expect(rankLabel(9)).toBe("Rang 9");
  });

  test("a losing grid reads as lost", () => {
    expect(rankLabel(null)).toBe("Perdu");
  });
});

describe("rankTone", () => {
  test("winners and losers do not look alike", () => {
    expect(rankTone(3)).toBe("win");
    expect(rankTone(null)).toBe("lose");
  });
});

describe("gridSummary", () => {
  test("numbers and the chance number, separated", () => {
    expect(gridSummary([1, 7, 9, 22, 40], 3)).toBe("1 · 7 · 9 · 22 · 40 + 3");
  });
});

describe("matchSummary", () => {
  test("singular without the chance number", () => {
    expect(matchSummary(1, false)).toBe("1 numéro");
  });

  test("plural with the chance number", () => {
    expect(matchSummary(3, true)).toBe("3 numéros + n° chance");
  });
});

describe("drawDate", () => {
  test("a French date and time", () => {
    expect(drawDate("2026-12-12T19:30:00Z")).toMatch(/2026/);
    expect(drawDate("2026-12-12T19:30:00Z")).toMatch(/19:30|20:30/);
  });
});
