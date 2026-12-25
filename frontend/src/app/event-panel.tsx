"use client";
import { aquaflowFetch } from "./demo-client";

import { useEffect, useState } from "react";

type IndustrialEvent = {
  id: number;
  tempo_s: number;
  codigo: string;
  tipo: string;
  severidade: string;
  descricao: string;
};

type Props = {
  simulationId: string;
  passos: number | null;
};

type Resultado = {
  passos: number;
  eventos: IndustrialEvent[];
  erro: boolean;
};

export default function EventPanel({ simulationId, passos }: Props) {
  const [resultado, setResultado] = useState<Resultado | null>(null);

  useEffect(() => {
    if (passos === null) return;

    const controller = new AbortController();

    async function carregar() {
      try {
        const sync = await aquaflowFetch("/api/events/sync", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            simulation_id: simulationId,
            passos,
          }),
          signal: controller.signal,
        });

        if (!sync.ok) throw new Error("Sincronizacao indisponivel");

        const history = await aquaflowFetch(
          `/api/events/history?simulation_id=${simulationId}&limit=60`,
          {
            signal: controller.signal,
            cache: "no-store",
          },
        );

        if (!history.ok) throw new Error("Historico indisponivel");

        const data = await history.json();

        if (!controller.signal.aborted) {
          setResultado({
            passos: passos!,
            eventos: data.events,
            erro: false,
          });
        }
      } catch {
        if (!controller.signal.aborted) {
          setResultado((anterior) => ({
            passos: passos!,
            eventos: anterior?.eventos ?? [],
            erro: true,
          }));
        }
      }
    }

    carregar();

    return () => controller.abort();
  }, [simulationId, passos]);

  const eventos = resultado?.eventos ?? [];
  const atual = resultado?.passos === passos ? resultado : null;

  const status = atual?.erro
    ? "Persistencia indisponivel"
    : atual
      ? "Historico sincronizado"
      : "Sincronizando eventos";

  return (
    <section className="rounded-xl border border-slate-700 bg-slate-900/60 p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="font-semibold">Alarmes e eventos</h2>
          <p className="text-xs text-slate-400">
            Ultimos 60 registros da sessao
          </p>
        </div>

        <span className={`text-xs ${
          atual?.erro ? "text-amber-400" : "text-cyan-400"
        }`}>
          {status}
        </span>
      </div>

      {atual?.erro && (
        <p role="alert" className="mb-3 text-sm text-amber-400">
          Nao foi possivel atualizar o historico.
        </p>
      )}

      {eventos.length === 0 ? (
        <p className="py-6 text-sm text-slate-400">
          Nenhum evento armazenado.
        </p>
      ) : (
        <div className="max-h-80 overflow-auto">
          <table className="w-full text-left text-sm">
            <thead className="sticky top-0 bg-slate-900 text-slate-400">
              <tr>
                <th className="p-2">Tempo</th>
                <th className="p-2">Evento</th>
                <th className="p-2">Severidade</th>
              </tr>
            </thead>
            <tbody>
              {[...eventos].reverse().map((evento) => (
                <tr key={evento.id} className="border-t border-slate-700">
                  <td className="whitespace-nowrap p-2">
                    {evento.tempo_s} s
                  </td>
                  <td className="p-2">
                    <div>{evento.descricao}</div>
                    <div className="text-xs text-slate-500">
                      {evento.codigo}
                    </div>
                  </td>
                  <td className={`p-2 ${
                    evento.severidade === "CRITICAL"
                      ? "text-red-400"
                      : evento.severidade === "WARNING"
                        ? "text-amber-400"
                        : "text-cyan-400"
                  }`}>
                    {evento.severidade}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
