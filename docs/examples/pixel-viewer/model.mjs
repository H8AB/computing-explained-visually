// Coordinates use x rightwards, y downwards. Cells use zero-based [column,row].
export const original = [[1,1],[3,1],[1,3]];
export const moved = original.map(([x,y]) => [x+1,y+1]);
export function sampledCells() {
  const cells = [];
  for (let row=0; row<6; row++) for (let col=0; col<6; col++) {
    const x=col+0.5, y=row+0.5;
    // Deliberately include centers exactly on the diagonal; a teaching convention.
    if (x>=2 && y>=2 && x+y<=6) cells.push([col,row]);
  }
  return cells;
}
export function moveStage(stage, delta) {
  return Math.max(0, Math.min(3, stage+delta));
}
