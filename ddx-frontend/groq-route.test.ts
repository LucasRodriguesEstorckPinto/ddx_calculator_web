import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { POST } from "@/app/api/groq/route";

const body = {
  prompt: "Explique.",
  expression: "x**2",
  operation: "Derivada",
  result: { computedResult: "2*x" },
};

function ask(payload: unknown) {
  return POST(
    new Request("http://localhost/api/groq", {
      method: "POST",
      body: typeof payload === "string" ? payload : JSON.stringify(payload),
    })
  );
}

describe("POST /api/groq", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    vi.stubEnv("GROQ_API_KEY", "test-key");
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it("answers 503 without a key and never calls Groq", async () => {
    vi.stubEnv("GROQ_API_KEY", "");

    expect((await ask(body)).status).toBe(503);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("returns the text from the model", async () => {
    fetchMock.mockResolvedValue(
      Response.json({ choices: [{ message: { content: "É $2x$." } }] })
    );

    const response = await ask(body);

    expect(await response.json()).toEqual({ text: "É $2x$." });
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBe("Bearer test-key");
  });

  it.each([
    ["not json", 400],
    [{ ...body, prompt: "" }, 400],
    [{ ...body, prompt: "x".repeat(1_001) }, 400],
    [{ ...body, expression: 5 }, 400],
    ["x".repeat(40_001), 413],
  ])("rejects invalid input %#", async (payload, status) => {
    expect((await ask(payload)).status).toBe(status);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it.each([
    [429, 429],
    [500, 502],
  ])("maps upstream status %i to %i", async (upstream, status) => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    fetchMock.mockResolvedValue(new Response("", { status: upstream }));

    expect((await ask(body)).status).toBe(status);
  });

  it("answers 502 when the request fails", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    fetchMock.mockRejectedValue(new Error("network"));

    expect((await ask(body)).status).toBe(502);
  });
});
