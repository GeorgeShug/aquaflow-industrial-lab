export async function POST(request: Request) {
    if (process.env.NEXT_PUBLIC_AQUAFLOW_DEMO === "true") {
      return Response.json(
        { error: "Demo mode: API disabled" },
        { status: 404 }
      );
    }

  let payload: unknown;

  try {
    payload = await request.json();
  } catch {
    return Response.json(
      { error: "JSON invalido" },
      { status: 400 },
    );
  }

  const base =
    process.env.AQUAFLOW_API_URL ?? "http://127.0.0.1:8001";

  try {
    const url = new URL("/api/telemetry/samples", base);

    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });

    return Response.json(await response.json(), {
      status: response.status,
    });
  } catch {
    return Response.json(
      { error: "Persistencia indisponivel" },
      { status: 503 },
    );
  }
}
