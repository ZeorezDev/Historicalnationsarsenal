// Blockbench MCP execute_script body: give thin, unrotated detail cubes a whole-unit depth by growing
// them INWARD (toward their bone's origin), so box UV gets whole-pixel side faces in Minecraft while
// the visible outer surface stays where it is.
const re = new RegExp(params.pattern);
const changed = [];
Undo.initEdit({elements: Cube.all});
for (const c of Cube.all) {
  if (!re.test(c.name)) continue;
  const origin = c.parent && c.parent.origin ? c.parent.origin : [0, 0, 0];
  const sizes = [0, 1, 2].map(i => c.to[i] - c.from[i]);
  const a = sizes.indexOf(Math.min(...sizes));   // only the depth axis (thinnest side)
  // a rotation about the depth axis itself keeps that axis in place; any other rotation would move it
  if ([0, 1, 2].some(i => i !== a && c.rotation[i] !== 0)) continue;
  {
    const size = sizes[a];
    if (size >= 1) continue;
    const center = (c.from[a] + c.to[a]) / 2;
    if (center < origin[a]) c.to[a] = c.from[a] + 1; else c.from[a] = c.to[a] - 1;
    changed.push(c.name + ":" + "xyz"[a]);
  }
}
Undo.finishEdit('thicken details');
Canvas.updateAll();
return changed;
