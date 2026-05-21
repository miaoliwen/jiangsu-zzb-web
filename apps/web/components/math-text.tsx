"use client";

import katex from "katex";

interface MathTextProps {
  expression: string;
}

export function MathText({ expression }: MathTextProps) {
  const html = katex.renderToString(expression, {
    throwOnError: false,
    displayMode: true
  });

  return <div dangerouslySetInnerHTML={{ __html: html }} />;
}
