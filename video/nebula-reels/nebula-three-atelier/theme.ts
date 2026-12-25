export const C = {
  tt: '#14322E', tf: '#2F6A62', tq: '#64B6AC', cr: '#FAF5C6', da: '#FDD692', fe: '#A81F0D', ar: '#E1CE7A', wh: '#FFFFFF',
};
export type RGB = [number, number, number];
export const rgb = (h: string): RGB => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)) as RGB;
