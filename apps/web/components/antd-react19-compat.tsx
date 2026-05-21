"use client";

import { unstableSetRender } from "antd";
import type { Root } from "react-dom/client";
import { createRoot } from "react-dom/client";

type RenderContainer = (Element | DocumentFragment) & {
  __denkogeAntdRoot__?: Root;
};

declare global {
  var __DENKOGE_ANTD_REACT19_PATCHED__: boolean | undefined;
}

if (typeof window !== "undefined" && !globalThis.__DENKOGE_ANTD_REACT19_PATCHED__) {
  unstableSetRender((node, container) => {
    const host = container as RenderContainer;
    host.__denkogeAntdRoot__ ??= createRoot(container);

    const root = host.__denkogeAntdRoot__;
    root.render(node);

    return async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
      root.unmount();
      host.__denkogeAntdRoot__ = undefined;
    };
  });

  globalThis.__DENKOGE_ANTD_REACT19_PATCHED__ = true;
}

export function AntdReact19Compat() {
  return null;
}
