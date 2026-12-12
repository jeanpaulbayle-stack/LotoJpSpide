import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";

import {
  createDraw,
  createGrid,
  createParticipant,
  deleteGrid,
  deleteParticipant,
  listDraws,
  listGrids,
  listParticipants,
} from "../api/generated/sdk.gen";
import { unwrap } from "../api/unwrap";
import { drawDate, gridSummary, matchSummary, rankLabel, rankTone } from "../loto/labels";

/** One loto ball: a number, and the chance number reads differently. */
const Ball = ({ n, chance = false }: { n: number; chance?: boolean }) => (
  <span
    className={`inline-flex size-11 items-center justify-center rounded-full text-lg font-bold text-white shadow ${
      chance ? "bg-rose-600" : "bg-amber-500"
    }`}
  >
    {n}
  </span>
);

const DrawBalls = ({ numbers, chanceNumber }: { numbers: number[]; chanceNumber: number }) => (
  <div className="flex flex-wrap items-center gap-2">
    {numbers.map((n) => (
      <Ball key={n} n={n} />
    ))}
    <span className="px-1 text-sm text-stone-500">n° chance</span>
    <Ball n={chanceNumber} chance />
  </div>
);

const rankClass = (tone: "win" | "lose"): string =>
  tone === "win" ? "rounded bg-emerald-100 px-2 py-0.5 text-emerald-800" : "rounded bg-stone-100 px-2 py-0.5 text-stone-500";

const Home = () => {
  const queryClient = useQueryClient();
  const [selectedDrawId, setSelectedDrawId] = useState<number | null>(null);
  const [name, setName] = useState("");

  const draws = useQuery({
    queryKey: ["draws"],
    queryFn: () => unwrap(listDraws({ throwOnError: true })),
  });
  const participants = useQuery({
    queryKey: ["participants"],
    queryFn: () => unwrap(listParticipants({ throwOnError: true })),
  });
  const grids = useQuery({
    queryKey: ["grids"],
    queryFn: () => unwrap(listGrids({ throwOnError: true })),
  });

  const refresh = (keys: string[]) => {
    for (const key of keys) {
      queryClient.invalidateQueries({ queryKey: [key] });
    }
  };

  const drawMutation = useMutation({
    mutationFn: () => unwrap(createDraw({ throwOnError: true })),
    onSuccess: (draw) => {
      refresh(["draws"]);
      setSelectedDrawId(draw.id);
    },
  });
  const participantMutation = useMutation({
    mutationFn: (newName: string) => unwrap(createParticipant({ body: { name: newName }, throwOnError: true })),
    onSuccess: () => {
      setName("");
      refresh(["participants"]);
    },
  });
  const participantDelete = useMutation({
    mutationFn: (participantId: number) =>
      unwrap(deleteParticipant({ path: { participant_id: participantId }, throwOnError: true })),
    onSuccess: () => refresh(["participants", "grids", "draws"]),
  });
  const gridMutation = useMutation({
    mutationFn: (participantId: number) =>
      unwrap(createGrid({ body: { participant_id: participantId, random: true }, throwOnError: true })),
    onSuccess: () => refresh(["grids", "participants"]),
  });
  const gridDelete = useMutation({
    mutationFn: (gridId: number) => unwrap(deleteGrid({ path: { grid_id: gridId }, throwOnError: true })),
    onSuccess: () => refresh(["grids", "participants", "draws"]),
  });

  const error =
    drawMutation.error?.message ??
    participantMutation.error?.message ??
    participantDelete.error?.message ??
    gridMutation.error?.message ??
    gridDelete.error?.message;

  const drawList = draws.data ?? [];
  const selected = drawList.find((draw) => draw.id === selectedDrawId) ?? drawList[0];

  return (
    <main className="mx-auto flex min-h-full max-w-3xl flex-col gap-8 p-6">
      <header className="flex flex-col gap-2">
        <h1 className="text-3xl font-semibold">Tirage du Loto</h1>
        <p className="text-stone-600">
          5 numéros de 1 à 49 et un numéro chance de 1 à 10, tirés au hasard. Les grilles des
          participants sont comparées au tirage et classées comme au Loto.
        </p>
      </header>

      <section className="flex flex-col gap-4 rounded-xl border border-stone-200 bg-white p-6 shadow-sm">
        <div className="flex items-center justify-between gap-4">
          <h2 className="text-xl font-semibold">Nouveau tirage</h2>
          <button
            type="button"
            onClick={() => drawMutation.mutate()}
            disabled={drawMutation.isPending}
            className="rounded-lg bg-amber-500 px-6 py-3 text-lg font-bold text-white shadow transition hover:bg-amber-600 disabled:opacity-50"
          >
            {drawMutation.isPending ? "Tirage…" : "Tirer !"}
          </button>
        </div>
        {error !== undefined && <p className="text-sm text-rose-700">{error}</p>}
        {selected !== undefined && (
          <div className="flex flex-col gap-4">
            <p className="text-sm text-stone-500">Tirage du {drawDate(selected.created_at)}</p>
            <DrawBalls numbers={selected.numbers} chanceNumber={selected.chance_number} />
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-stone-200 text-stone-500">
                    <th className="py-2 pr-4 font-medium">Participant</th>
                    <th className="py-2 pr-4 font-medium">Grille</th>
                    <th className="py-2 pr-4 font-medium">Résultat</th>
                    <th className="py-2 font-medium">Rang</th>
                  </tr>
                </thead>
                <tbody>
                  {selected.results.map((result) => (
                    <tr key={result.grid_id} className="border-b border-stone-100">
                      <td className="py-2 pr-4 font-medium">{result.participant_name}</td>
                      <td className="py-2 pr-4">
                        {gridSummary(result.numbers, result.chance_number)}
                      </td>
                      <td className="py-2 pr-4">{matchSummary(result.matches, result.chance_matched)}</td>
                      <td className="py-2">
                        <span className={rankClass(rankTone(result.rank))}>{rankLabel(result.rank)}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {selected.results.length === 0 && (
                <p className="py-3 text-sm text-stone-500">
                  Aucune grille en jeu : ajoutez des participants et des grilles pour jouer.
                </p>
              )}
            </div>
          </div>
        )}
      </section>

      <section className="flex flex-col gap-4 rounded-xl border border-stone-200 bg-white p-6 shadow-sm">
        <h2 className="text-xl font-semibold">Participants et grilles</h2>
        <form
          className="flex gap-2"
          onSubmit={(event) => {
            event.preventDefault();
            if (name.trim() !== "") {
              participantMutation.mutate(name.trim());
            }
          }}
        >
          <input
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Nom du participant"
            className="flex-1 rounded-lg border border-stone-300 px-3 py-2"
          />
          <button
            type="submit"
            disabled={participantMutation.isPending}
            className="rounded-lg bg-stone-800 px-4 py-2 font-medium text-white hover:bg-stone-900 disabled:opacity-50"
          >
            Ajouter
          </button>
        </form>
        <ul className="flex flex-col gap-3">
          {(participants.data ?? []).map((participant) => (
            <li key={participant.id} className="rounded-lg border border-stone-200 p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="font-medium">
                  {participant.name}
                  <span className="ml-2 text-sm font-normal text-stone-500">
                    {participant.grid_count} grille{participant.grid_count > 1 ? "s" : ""}
                  </span>
                </span>
                <span className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => gridMutation.mutate(participant.id)}
                    disabled={gridMutation.isPending}
                    className="rounded-lg border border-stone-300 px-3 py-1.5 text-sm hover:bg-stone-50 disabled:opacity-50"
                  >
                    Grille aléatoire
                  </button>
                  <button
                    type="button"
                    onClick={() => participantDelete.mutate(participant.id)}
                    disabled={participantDelete.isPending}
                    className="rounded-lg border border-rose-200 px-3 py-1.5 text-sm text-rose-700 hover:bg-rose-50 disabled:opacity-50"
                  >
                    Retirer
                  </button>
                </span>
              </div>
              <ul className="mt-2 flex flex-col gap-1">
                {(grids.data ?? [])
                  .filter((grid) => grid.participant_id === participant.id)
                  .map((grid) => (
                    <li key={grid.id} className="flex items-center justify-between gap-2 text-sm text-stone-600">
                      <span>{gridSummary(grid.numbers, grid.chance_number)}</span>
                      <button
                        type="button"
                        onClick={() => gridDelete.mutate(grid.id)}
                        className="text-rose-700 hover:underline"
                      >
                        Supprimer
                      </button>
                    </li>
                  ))}
              </ul>
            </li>
          ))}
        </ul>
        {(participants.data ?? []).length === 0 && (
          <p className="text-sm text-stone-500">Aucun participant pour l'instant.</p>
        )}
      </section>

      <section className="flex flex-col gap-3 rounded-xl border border-stone-200 bg-white p-6 shadow-sm">
        <h2 className="text-xl font-semibold">Historique des tirages</h2>
        {drawList.length === 0 ? (
          <p className="text-sm text-stone-500">Aucun tirage enregistré.</p>
        ) : (
          <ul className="flex flex-col divide-y divide-stone-100">
            {drawList.map((draw) => (
              <li key={draw.id}>
                <button
                  type="button"
                  onClick={() => setSelectedDrawId(draw.id)}
                  className={`flex w-full items-center justify-between gap-4 py-2 text-left ${
                    selected?.id === draw.id ? "font-semibold" : ""
                  }`}
                >
                  <span>{drawDate(draw.created_at)}</span>
                  <span className="flex items-center gap-1">
                    {draw.numbers.map((n) => (
                      <Ball key={n} n={n} />
                    ))}
                    <Ball n={draw.chance_number} chance />
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
};

export const Route = createFileRoute("/")({
  component: Home,
});
