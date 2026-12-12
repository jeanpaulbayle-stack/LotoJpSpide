/**
 * Pure display helpers for the loto page: labels and date formatting, in French.
 * No React and no API here, so the page's logic is testable on its own.
 */

/** The rank a grid won, as the game names it ("Rang 3"), or what a losing grid reads. */
export const rankLabel = (rank: number | null): string =>
  rank === null ? "Perdu" : `Rang ${rank}`;

/** The rank's highlight: winners get an accent, losers stay quiet. */
export const rankTone = (rank: number | null): "win" | "lose" =>
  rank === null ? "lose" : "win";

/** A grid's summary, as a player reads it: "1 · 7 · 9 · 22 · 40 + 3". */
export const gridSummary = (numbers: readonly number[], chanceNumber: number): string =>
  `${numbers.join(" · ")} + ${chanceNumber}`;

/** How many of a grid's numbers are in the draw, when the page shows it again. */
export const matchSummary = (matches: number, chanceMatched: boolean): string =>
  chanceMatched ? `${matches} numéro${matches > 1 ? "s" : ""} + n° chance` : `${matches} numéro${matches > 1 ? "s" : ""}`;

/** A draw's date, in the reader's locale. */
export const drawDate = (createdAt: string): string =>
  new Date(createdAt).toLocaleString("fr-FR", { dateStyle: "medium", timeStyle: "short" });
