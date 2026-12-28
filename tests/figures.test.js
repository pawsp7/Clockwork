import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';

/** The 3D edition's battle models are made from the gallery's: check that the two have not drifted apart. */

const root = new URL('../', import.meta.url);
const read = (path) => readFileSync(new URL(path, root));

function glb(path) {
  const b = read(path);
  assert.equal(b.toString('latin1', 0, 4), 'glTF', path);
  return JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12)));
}
const names = (list) => list.map((x) => x.name).sort();

for (const file of readdirSync(new URL('3d/models/', root))) {
  const id = file.replace('.glb', '');
  test(`3D: ${id} has the moves, bones and faces of her figurine`, () => {
    const slim = glb(`3d/models/${file}`);
    const full = glb(`gallery/models/${file}`);
    const meta = JSON.parse(read(`gallery/models/${id}.json`));
    assert.deepEqual(names(slim.animations), names(full.animations));
    assert.equal(slim.skins[0].joints.length, full.skins[0].joints.length);
    for (const [move, { faces }] of Object.entries(meta.moves)) {
      assert.ok(slim.animations.some((a) => a.name === move), `${id}: ${move}`);
      for (const [, face] of faces) assert.ok(existsSync(new URL(`gallery/models/${face}`, root)), face);
    }
  });
}

test('3D: every pose the party strikes exists in its figurine', () => {
  const src = read('3d/heroes.js').toString();
  const looks = [...src.matchAll(/^ {2}(\w+): \{ (idle: .*) \},$/gm)];
  assert.ok(looks.length >= 6, 'found the pose tables');
  for (const [, id, poses] of looks) {
    const { moves } = JSON.parse(read(`gallery/models/${id}.json`));
    for (const [, move, at = 0, to = 0] of poses.matchAll(/\['(\w+)'(?:, ([\d.]+))?(?:, ([\d.]+))?\]/g)) {
      assert.ok(moves[move], `${id} has no ${move}`);
      assert.ok(Math.max(at, to) <= moves[move].seconds, `${id}: ${move} is shorter than ${Math.max(at, to)}s`);
    }
  }
});
