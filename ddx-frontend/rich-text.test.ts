import { describe, expect, it } from "vitest";

import { toParagraphs } from "@/lib/rich-text";

describe("toParagraphs", () => {
  it.each(["$x^2$", "\\(x^2\\)"])("reads inline math from %s", (math) => {
    expect(toParagraphs(`Veja ${math} aqui`)).toEqual([
      [
        { type: "text", value: "Veja " },
        { type: "inline", value: "x^2" },
        { type: "text", value: " aqui" },
      ],
    ]);
  });

  it.each(["$$\nx^2\n$$", "\\[x^2\\]"])("reads block math from %s", (math) => {
    expect(toParagraphs(`Antes\n\n${math}\n\nDepois`)).toEqual([
      [{ type: "text", value: "Antes" }],
      [{ type: "block", value: "x^2" }],
      [{ type: "text", value: "Depois" }],
    ]);
  });

  it("removes heading marks and code fences but keeps the content", () => {
    expect(toParagraphs("## Título\n```\nx = 1\n```")).toEqual([
      [{ type: "text", value: "Título" }],
      [{ type: "text", value: "x = 1" }],
    ]);
  });

  it("leaves a lone dollar sign as text", () => {
    expect(toParagraphs("custa $5")).toEqual([[{ type: "text", value: "custa $5" }]]);
  });
});
