const OLD: [number, number][] = [[3.2, 5.0], [5.7, 13.25], [14.8, 15.65], [16.9, 18.66], [19.1, 31.9], [44.7, 46.5], [47.28, 49.82], [50.06, 53.78], [59.92, 61.5], [65.75, 66.7], [75.45, 82.06], [82.94, 85.9], [86.42, 89.85], [91.25, 95.0], [95.52, 97.54], [98.08, 99.5], [100.52, 100.92], [101.48, 102.04], [102.44, 105.4], [106.85, 111.26], [112.08, 119.9]];
const NEW: [number, number][] = [[3.9, 9.887], [10.771, 12.6], [14.75, 15.9], [16.6, 17.029], [17.365, 23.851], [24.066, 24.959], [25.584, 26.492], [27.054, 32.0], [44.9, 46.691], [46.926, 51.469], [51.953, 53.9], [59.7, 61.7], [65.55, 66.8], [75.2, 82.281], [82.751, 89.95], [91.45, 92.98], [93.448, 95.179], [95.842, 97.578], [97.899, 99.839], [100.114, 104.5], [106.4, 111.215], [112.08, 113.333], [113.951, 118.412], [119.195, 120.2]];
const cutToSrc = (L: [number, number][], t: number) => {
  let acc = 0;
  for (const [a, b] of L) {
    if (t <= acc + (b - a)) return a + Math.max(0, t - acc);
    acc += b - a;
  }
  return L[L.length - 1][1] + (t - acc);
};
const srcToCut = (L: [number, number][], s: number) => {
  let acc = 0;
  for (const [a, b] of L) {
    if (s < a) return acc;
    if (s <= b) return acc + (s - a);
    acc += b - a;
  }
  return acc + (s - L[L.length - 1][1]);
};
/** time in the first edit → time in the new edit */
export const o2n = (t: number) => srcToCut(NEW, cutToSrc(OLD, t));
/** time in the new edit → time in the first edit (scene keyframes were authored on it) */
export const n2o = (t: number) => srcToCut(OLD, cutToSrc(NEW, t));
