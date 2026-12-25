import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from 'remotion';
import { C } from './theme';
import { H, W, load } from './cloud';
import { OUT } from './motion';
import type { Cloud, Dot } from './cloud';

const FONTS: [string, string][] = [['OutfitXB', 'Outfit-ExtraBold'], ['OutfitBlack', 'Outfit-Black'], ['OutfitLight', 'Outfit-Light'],
  ['JBMono', 'JetBrainsMono-Bold'], ['RobotoSlab', 'RobotoSlab-Bold']];
export type Assets = { cloud: Cloud; dots: Dot[]; pair: number[] };
let assets: Promise<Assets> | null = null; // once per browser tab

export const useAssets = (): Assets | null => {
  const [data, set] = useState<Assets | null>(null);
  const [handle] = useState(() => delayRender('cloud and fonts', { timeoutInMilliseconds: 120000 }));
  useEffect(() => {
    assets ??= Promise.all([load(staticFile, OUT), ...FONTS.map(async ([name, file]) => {
      document.fonts.add(await new FontFace(name, `url(${staticFile(`fonts/${file}.ttf`)})`).load());
    })]).then(([a]) => a as Assets);
    assets.then(set);
  }, []);
  useLayoutEffect(() => { if (data) continueRender(handle); }, [data, handle]);
  return data;
};

/** A canvas painted before the frame is captured. */
export const Paint: React.FC<{ draw: (ctx: CanvasRenderingContext2D) => void }> = ({ draw }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => { const ctx = ref.current!.getContext('2d')!; ctx.clearRect(0, 0, W, H); draw(ctx); });
  return <canvas ref={ref} width={W} height={H} style={{ position: 'absolute', inset: 0 }} />;
};

/** Plain colour with the LInA fine line pattern. */
export const Ground: React.FC<{ pad?: 'tt' | 'tf' | 'cr'; children?: React.ReactNode }> = ({ pad, children }) => (
  <AbsoluteFill style={{ background: pad ? C[pad] : C.wh }}>{pad && <Img src={staticFile(`lina/pad_${pad}.png`)} style={{ position: 'absolute', inset: 0 }} />}{children}</AbsoluteFill>
);
