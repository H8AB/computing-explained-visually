import assert from 'node:assert/strict';
import {original,moved,sampledCells,moveStage} from './model.mjs';
assert.deepEqual(original,[[1,1],[3,1],[1,3]]);
assert.deepEqual(moved,[[2,2],[4,2],[2,4]]);
// Two center samples lie exactly on the inclusive diagonal.
assert.deepEqual(sampledCells(),[[2,2],[3,2],[2,3]]);
assert.equal(moveStage(0,-1),0);
assert.equal(moveStage(3,1),3);
assert.equal(moveStage(1,1),2);
console.log('Triangle translation, three inclusive center samples and bounded state changes passed.');
