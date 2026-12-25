"use client";
import { aquaflowFetch, MODO_DEMO } from "./demo-client";

import { useEffect, useState } from "react";

import { createSession, readSession, rememberSession } from "./simulation-session";
import EventPanel from "./event-panel";

type Telemetria = {
  tempo_s: number;
  nivel_pct: number;
  volume_l: number;
  capacidade_l: number;
  vazao_entrada_l_min: number;
  vazao_saida_l_min: number;
  bomba_ligada: boolean;
  bloqueio: boolean;
  modo: string;
};

type Resultado = {
  passo: number;
  dados: Telemetria | null;
  erro: boolean;
};

export default function Home() {
  const [passos, setPassos] = useState(0);
  const [executando, setExecutando] = useState(false);
  const [resultado, setResultado] = useState<Resultado | null>(null);
  const [historico, setHistorico] = useState<Telemetria[]>([]);
  const [repetir, setRepetir] = useState(0);
  const [simulationId, setSimulationId] = useState<string | null>(null);
  const [persistencia, setPersistencia] = useState<
    "consultando" | "gravando" | "salva" | "indisponivel"
  >("consultando");

  const atual = resultado?.passo === passos ? resultado : null;
  const dados = resultado?.dados ?? null;
  const ligado = dados?.bomba_ligada === true;
  const nivel = dados?.nivel_pct ?? 0;

  useEffect(() => {
    const controller = new AbortController();
    const session = readSession();

    async function restaurar() {
      let passo = session.passos;

      try {
        const response = await aquaflowFetch(
          `/api/telemetry/history?simulation_id=${session.id}&limit=60`,
          { signal: controller.signal, cache: "no-store" },
        );

        if (!response.ok) throw new Error("Historico indisponivel");

        const data: { samples: Telemetria[] } = await response.json();

        if (controller.signal.aborted) return;

        const samples = data.samples;
        const ultimo = samples.at(-1);

        passo = Math.max(
          passo,
          Math.min(720, Math.floor((ultimo?.tempo_s ?? 0) / 10)),
        );

        setHistorico(samples.slice(-60));
      } catch {
        if (controller.signal.aborted) return;
        setPersistencia("indisponivel");
      }

      rememberSession({ id: session.id, passos: passo });
      setPassos(passo);
      setSimulationId(session.id);
    }

    void restaurar();

    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (!simulationId) return;

    const controller = new AbortController();

    aquaflowFetch(`/api/telemetry?passos=${passos}`, {
      signal: controller.signal,
      cache: "no-store",
    })
      .then((r) => {
        if (!r.ok) throw new Error("API indisponivel");
        return r.json();
      })
      .then((d: Telemetria) => {
        if (controller.signal.aborted) return;

        setResultado({ passo: passos, dados: d, erro: false });

        setHistorico((h) => [
          ...h.filter((item) => item.tempo_s < d.tempo_s),
          d,
        ].slice(-60));

        rememberSession({ id: simulationId, passos });

        setPersistencia((status) =>
          status === "consultando" ? "gravando" : status
        );

        void aquaflowFetch("/api/telemetry/samples", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            simulation_id: simulationId,
            passos,
          }),
        })
          .then((response) => {
            if (!response.ok) {
              throw new Error("Persistencia indisponivel");
            }

            if (!controller.signal.aborted) {
              setPersistencia("salva");
            }
          })
          .catch(() => {
            if (!controller.signal.aborted) {
              setPersistencia("indisponivel");
            }
          });
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setResultado((anterior) => ({ passo: passos, dados: anterior?.dados ?? null, erro: true }));
          setExecutando(false);
        }
      });

    return () => controller.abort();
  }, [passos, repetir, simulationId]);

  useEffect(() => {
    if (!executando || !atual?.dados || atual.erro || passos >= 720) return;

    const timer = setTimeout(() => {
      setPassos((p) => Math.min(p + 1, 720));
    }, 1000);

    return () => clearTimeout(timer);
  }, [executando, atual, passos]);

  function reiniciar() {
    const session = createSession();
    rememberSession(session);
    setSimulationId(session.id);
    setPersistencia("consultando");
    setExecutando(false);
    setPassos(0);
    setHistorico([]);
    setResultado(null);
    setRepetir((r) => r + 1);
  }

  const indicadores = [
    ["Nível do reservatório", dados ? `${nivel.toFixed(1)}%` : "—"],
    ["Volume", dados ? `${dados.volume_l.toFixed(1)} L` : "—"],
    ["Vazão de entrada", dados ? `${dados.vazao_entrada_l_min} L/min` : "—"],
    ["Vazão de saída", dados ? `${dados.vazao_saida_l_min} L/min` : "—"],
  ];

  return (
    <main className="min-h-screen bg-[#0b1420] p-5 text-slate-200 md:p-8">
      <div className="mx-auto max-w-[1440px] space-y-5">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-700 pb-5">
          <div>
            <p className="text-xs tracking-[.3em] text-cyan-400">
              INDUSTRIAL AUTOMATION LAB
            </p>
            <h1 className="text-3xl font-bold tracking-tight">
              AQUA<span className="text-cyan-400">FLOW</span>
            </h1>
            <p className="text-sm text-slate-400">
              Supervisório de processo industrial
            </p>
          </div>

          <div className="rounded-full border border-cyan-800 bg-cyan-950 px-4 py-2 text-sm text-cyan-300">
            {atual?.erro ? "API indisponível" : dados ? (MODO_DEMO ? "Simulação no navegador" : "Telemetria conectada") : "Consultando API"}
          </div>
        </header>

        <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-slate-400">
          <span>{MODO_DEMO ? "DEMONSTRAÇÃO PÚBLICA — SEM BANCO DE DADOS" : "AMBIENTE EXCLUSIVAMENTE SIMULADO"}</span>

          <span className={persistencia === "indisponivel" ? "text-amber-400" : "text-cyan-300"}>
            {persistencia === "salva"
              ? (MODO_DEMO ? "HISTÓRICO TEMPORÁRIO" : "PERSISTÊNCIA ATIVA")
              : persistencia === "indisponivel"
                ? "PERSISTÊNCIA INDISPONÍVEL"
                : "CONECTANDO HISTÓRICO"}
          </span>

          <span title={simulationId ?? undefined}>
            SESSÃO: {simulationId?.slice(0, 8) ?? "—"}
          </span>
          <span>
            TEMPO VIRTUAL: {dados?.tempo_s ?? "—"} s
          </span>
        </div>

        {atual?.erro && (
          <div role="alert" className="rounded border border-amber-600 bg-amber-950 p-4 text-amber-200">
            API indisponível. Verifique o servidor Python.
            <button className="ml-3 underline" onClick={() => {
              setResultado(null);
              setRepetir((r) => r + 1);
            }}>
              Tentar novamente
            </button>
          </div>
        )}

        <section className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          {indicadores.map(([nome, valor]) => (
            <article key={nome} className="rounded-xl border border-slate-700 bg-[#132335] p-5">
              <p className="text-xs uppercase tracking-wider text-slate-400">{nome}</p>
              <p className="mt-2 font-mono text-2xl font-bold text-cyan-300">{valor}</p>
            </article>
          ))}
        </section>

        <section className="grid gap-4 lg:grid-cols-[2fr_1fr]">
          <article className="rounded-xl border border-slate-700 bg-[#101e2d] p-6">
            <h2 className="font-semibold">Diagrama de processo</h2>
            <p className="text-xs text-slate-400">Sistema de alimentação e reservatório</p>

            <div className="flex min-h-[320px] items-center justify-center py-8">
              <div className="w-28 shrink-0 text-center">
                <div className={`mx-auto grid h-16 w-16 place-items-center rounded-full border-4 ${ligado ? "border-emerald-500 bg-emerald-950" : "border-slate-500 bg-slate-800"}`}>
                  <span className={`text-4xl ${ligado ? "animate-spin text-emerald-400 motion-reduce:animate-none" : "text-slate-400"}`}>
                    ✣
                  </span>
                </div>
                <p className="mt-3 text-sm font-bold">P-101</p>
                <p className={`text-xs ${ligado ? "text-emerald-400" : "text-slate-400"}`}>
                  {dados ? ligado ? "EM OPERAÇÃO" : "PARADA" : "SEM DADOS"}
                </p>
              </div>

              <div className="relative -mt-12 h-5 w-[12%] bg-gradient-to-b from-slate-500 via-slate-300 to-slate-600 md:w-[22%]">
                <div className={`absolute inset-x-0 top-2 h-1 ${ligado ? "bg-cyan-400" : "bg-slate-600"}`} />
              </div>

              <div className="text-center">
                <div className="relative h-56 w-32 overflow-hidden rounded-2xl border-[5px] border-slate-500 bg-[#08121e] md:w-48">
                  <div
                    className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-blue-800 to-cyan-400 transition-all duration-700"
                    style={{ height: `${nivel}%` }}
                  />

                  {[30, 80, 95].map((limite) => (
                    <div key={limite}
                      className="absolute inset-x-0 border-t border-dashed border-slate-300/60"
                      style={{ bottom: `${limite}%` }}>
                      <span className="absolute right-1 -top-4 text-[10px]">
                        {limite}%
                      </span>
                    </div>
                  ))}

                  <div className="absolute inset-0 grid place-items-center font-mono text-3xl font-bold text-white drop-shadow-lg">
                    {dados ? `${nivel.toFixed(1)}%` : "—"}
                  </div>
                </div>
                <p className="mt-3 font-bold">TK-101</p>
                <p className="text-xs text-slate-400">CAPACIDADE: 100 L</p>
              </div>

              <div className="-mt-12 h-5 w-[10%] bg-gradient-to-b from-slate-500 via-slate-300 to-slate-600" />
            </div>
          </article>

          <article className="space-y-5 rounded-xl border border-slate-700 bg-[#132335] p-6">
            <h2 className="font-semibold">Controle operacional</h2>

            <div className="space-y-3 text-sm">
              <p>Modo: <strong className="text-cyan-300">AUTOMÁTICO</strong></p>
              <p>Bomba: <strong className={ligado ? "text-emerald-400" : "text-slate-300"}>
                {dados ? ligado ? "LIGADA" : "DESLIGADA" : "—"}
              </strong></p>
              <p>Intertravamento: <strong className={dados?.bloqueio ? "text-red-400" : "text-slate-300"}>
                {dados ? dados.bloqueio ? "ATIVO" : "INATIVO" : "—"}
              </strong></p>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <button disabled={!dados || atual?.erro || passos >= 720}
                onClick={() => setExecutando(!executando)}
                className="rounded-lg bg-cyan-600 px-3 py-3 font-semibold text-white hover:bg-cyan-500 disabled:opacity-40">
                {executando && passos < 720 ? "Pausar" : "Iniciar"}
              </button>

              <button disabled={!atual?.dados || atual.erro || executando || passos >= 720}
                onClick={() => setPassos((p) => Math.min(p + 1, 720))}
                className="rounded-lg border border-slate-500 px-3 py-3 hover:bg-slate-700 disabled:opacity-40">
                + Ciclo
              </button>

              <button onClick={reiniciar}
                className="col-span-2 rounded-lg border border-slate-600 px-3 py-3 hover:bg-slate-700">
                Reiniciar simulação
              </button>
            </div>

            <div className="rounded-lg border border-slate-700 bg-[#0b1420] p-4 text-xs">
              <p>Partida automática: 30%</p>
              <p>Parada automática: 80%</p>
              <p>Alarme crítico: 95%</p>
              <p className="mt-3 text-slate-400">1 segundo real ≈ 10 segundos virtuais</p>
            </div>
          </article>
        </section>

        <section className="rounded-xl border border-slate-700 bg-[#132335] p-6">
          <h2 className="font-semibold">Histórico de nível</h2>
          <p className="text-xs text-slate-400">Últimas 60 amostras</p>

          <div className="mt-5 flex h-36 items-end gap-1 border-b border-slate-500">
            {historico.map((item) => (
              <div
                key={item.tempo_s}
                title={`${item.tempo_s}s — ${item.nivel_pct}%`}
                className="min-w-[2px] flex-1 rounded-t bg-gradient-to-t from-cyan-900 to-cyan-400"
                style={{ height: `${item.nivel_pct}%` }}
              />
            ))}
          </div>

          <div className="mt-2 flex justify-between text-xs text-slate-400">
            <span>{historico[0]?.tempo_s ?? 0} s</span>
            <span>{dados?.tempo_s ?? 0} s</span>
          </div>
        </section>

        {simulationId && (
          <EventPanel
            key={simulationId}
            simulationId={simulationId}
            passos={dados ? Math.floor(dados.tempo_s / 10) : null}
          />
        )}

        <footer className="flex flex-wrap justify-between border-t border-slate-700 py-4 text-xs text-slate-400">
          <span>AquaFlow Industrial Lab · v0.4.0</span>
          <span>George Shug Sakihama · Projeto educacional</span>
        </footer>
      </div>
    </main>
  );
}
