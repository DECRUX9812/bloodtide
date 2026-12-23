// Torus wrap of a grid cell coordinate (ported to Blood, verified with blood-anything).
export function wrapcell(c, m) {
  let x = c;
  if (x < 0) x += m;
  if (x >= m) x -= m;
  return x;
}
