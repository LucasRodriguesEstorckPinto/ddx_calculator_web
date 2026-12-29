export type Segment = { type: "text" | "inline" | "block"; value: string };

const MATH =
  /\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$([^$\n]+?)\$/g;

export function cleanAnswer(text: string) {
  return text
    .replace(/^#{1,6}\s+/gm, "")
    .replace(/^```.*$/gm, "")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function parseSegments(text: string): Segment[] {
  const segments: Segment[] = [];
  let cursor = 0;

  for (const match of text.matchAll(MATH)) {
    if (match.index > cursor) {
      segments.push({ type: "text", value: text.slice(cursor, match.index) });
    }
    const block = match[1] ?? match[2];
    segments.push(
      block !== undefined
        ? { type: "block", value: block.trim() }
        : { type: "inline", value: (match[3] ?? match[4]).trim() }
    );
    cursor = match.index + match[0].length;
  }

  if (cursor < text.length) {
    segments.push({ type: "text", value: text.slice(cursor) });
  }
  return segments;
}

/** Divide a resposta em parágrafos; cada fórmula em bloco vira um parágrafo próprio. */
export function toParagraphs(text: string): Segment[][] {
  const paragraphs: Segment[][] = [];
  let current: Segment[] = [];

  const flush = () => {
    if (current.some((part) => part.value.trim())) paragraphs.push(current);
    current = [];
  };

  for (const segment of parseSegments(cleanAnswer(text))) {
    if (segment.type === "block") {
      flush();
      paragraphs.push([segment]);
    } else if (segment.type === "inline") {
      current.push(segment);
    } else {
      segment.value.split("\n\n").forEach((value, index) => {
        if (index > 0) flush();
        if (value) current.push({ type: "text", value });
      });
    }
  }
  flush();
  return paragraphs;
}
