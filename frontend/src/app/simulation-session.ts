const SESSION_KEY = "aquaflow.simulation.v1";

export type SimulationSession = {
  id: string;
  passos: number;
};

export function createSession(): SimulationSession {
  return {
    id: crypto.randomUUID(),
    passos: 0,
  };
}

export function readSession(): SimulationSession {
  try {
    const raw = localStorage.getItem(SESSION_KEY);

    if (raw) {
      const saved = JSON.parse(raw);

      const uuidPattern =
        /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

      if (
        typeof saved.id === "string" &&
        uuidPattern.test(saved.id) &&
        Number.isInteger(saved.passos) &&
        saved.passos >= 0 &&
        saved.passos <= 720
      ) {
        return saved;
      }
    }
  } catch {
    // Invalid or unavailable browser storage.
  }

  return createSession();
}

export function rememberSession(session: SimulationSession) {
  try {
    localStorage.setItem(
      SESSION_KEY,
      JSON.stringify(session),
    );
  } catch {
    // Simulation remains available without browser storage.
  }
}
