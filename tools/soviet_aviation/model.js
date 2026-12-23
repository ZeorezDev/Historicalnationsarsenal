// Blockbench MCP execute_script body for Historical Nations Arsenal v0.12.0 — Soviet Union Phase IV Aviation.
// Runs inside live Blockbench 5.2.4 on a fresh Free project (512x512 embedded canvas texture).
// Coordinates in metres: +Z = nose forward, +Y = up from ground/keel (Y=0), +X = aircraft's LEFT.
// v(x,y,z) converts to Blockbench space (-16*x, 16*y, -16*z).

const S = params.spec;
const idx = params.index || 0;
if (Project.name !== S.id || Outliner.elements.length) throw Error('Expected empty project ' + S.id);

const {
  id, arch, livery, span: W, length: L, height: H, body: B, y: Y, nose: N,
  cockpit_z: P, wing_y: A, root_chord: C, tip_chord: T, sweep: SW,
  engines: E, blades: D, prop_diam: R, pitch, fixed, armed, jet, seaplane, amphibian, roles
} = S;
const Q = roles.length;
const key = id.slice(3);
const is = (...ks) => ks.includes(key);
const { sqrt, sin, cos, tan, atan2, hypot, PI: pi, max, min, abs, floor, ceil, round } = Math;
const deg = 180 / pi, rad = pi / 180;
const sides = [-1, 1];
const v = (x, y, z) => [-16 * x, 16 * y, -16 * z];

Project.texture_width = Project.texture_height = 512;
const cv = document.createElement('canvas');
cv.width = cv.height = 512;
const ctx = cv.getContext('2d');

let seed = [...id].reduce((a, ch) => (a * 131 + ch.charCodeAt(0)) % 104729, 733 + idx * 97);
const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// Livery palettes: [upper1, upper2, darkAccent, underside, noseTrim]
const LIVERIES = {
  vvs_prewar_green: ['#4d5d3b', '#3f4e30', '#2e3924', '#7ea4b8', '#b63128'],
  vvs_silver:       ['#b6bec2', '#9ea8ad', '#6c757a', '#aeb8bd', '#b82d24'],
  vvs_amt4_green:   ['#4b5c3b', '#2b2f2d', '#354229', '#77a3bc', '#c12f25'],
  vvs_amt11_gray:   ['#66717a', '#424a52', '#333a40', '#7ca8c2', '#c62e24'],
  vvs_winter:       ['#dfe4e6', '#c5cdd1', '#4a5a3c', '#82acc2', '#c42b22'],
  lend_lease_od:    ['#54583d', '#464a32', '#343826', '#8d9499', '#bf2e24'],
  aeroflot_green:   ['#4c5c3f', '#3f4d34', '#2e3927', '#8fa5b2', '#26538c'],
  aeroflot_silver:  ['#c4ccd0', '#aeb8be', '#22528f', '#b8c2c7', '#22528f'],
  navy_maritime:    ['#53676c', '#3d4f54', '#2d3b3f', '#92a8b0', '#ba2f26'],
  vvs_jet_silver:   ['#c2cacf', '#a9b3b9', '#6e787e', '#b7c0c6', '#c42c23'],
  vvs_jet_rednose:  ['#c4ccd1', '#abb5bb', '#6e787e', '#b9c2c8', '#c82920'],
};
const pal = LIVERIES[livery] || LIVERIES.vvs_amt4_green;

// 25 tiles of 100x100 on 512x512 canvas (5x5 grid):
// 0: upper1, 1: upper2, 2: darkAccent, 3: underside, 4: tire rubber
// 5: dark gunmetal/steel, 6: intake/exhaust black, 7: machined duralumin/oleo, 8: cockpit A-14 gray
// 9: noseTrim/red/blue, 10: brown leather seat, 11: nav green/red, 12: translucent canopy glass
// 13: white/ivory, 14: exhaust heat bronze/rust, 15: cabin floor wood/linoleum
// 16..18: disruptive camo tiles, 19: corrugated/ribbed skin, 20: wing/tail Red Star on upper1
// 21: fuselage Red Star on upper2, 22: radiator/intake grille, 23: tactical number / CCCP code, 24: instrument gauges
const tileColors = [
  pal[0], pal[1], pal[2], pal[3], '#212426',
  '#454c50', '#131719', '#8d989e', '#4c575e', pal[4],
  '#6e4730', '#2e8b47', '#7ea8be6e', '#ece9dd', '#5a4032',
  '#5d5346', pal[0], pal[1], pal[0], pal[0],
  pal[0], pal[1], '#2b3133', pal[0], '#1e2426'
];

function drawRedStar(cx, cy, outerR) {
  const innerR = outerR * 0.39;
  // White + thin dark outline + red star
  for (const [scale, col] of [[1.16, '#1a1a1a'], [1.09, '#f2efe6'], [1.0, '#c8231e']]) {
    ctx.fillStyle = col;
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = (i % 2 === 0 ? outerR : innerR) * scale;
      const a = -pi / 2 + (i * pi) / 5;
      const px = cx + r * cos(a), py = cy + r * sin(a);
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.fill();
  }
}

for (let i = 0; i < 25; i++) {
  const tx = (i % 5) * 100, ty = floor(i / 5) * 100;
  ctx.save();
  ctx.translate(tx, ty);
  ctx.beginPath();
  ctx.rect(0, 0, 100, 100);
  ctx.clip();
  ctx.fillStyle = tileColors[i];
  ctx.fillRect(0, 0, 100, 100);

  // Decal tiles carry only the marking; the skin underneath shows through.
  const decal = [20, 21, 23].includes(i);
  if (decal) ctx.clearRect(0, 0, 100, 100);

  if (i === 12) {
    // Translucent cockpit & cabin glazing with subtle frame highlight
    ctx.clearRect(0, 0, 100, 100);
    ctx.fillStyle = 'rgba(135, 182, 206, 0.42)';
    ctx.fillRect(0, 0, 100, 100);
    ctx.fillStyle = 'rgba(225, 246, 255, 0.32)';
    ctx.fillRect(8, 6, 10, 88);
    ctx.fillRect(24, 6, 4, 88);
    ctx.strokeStyle = 'rgba(42, 54, 58, 0.72)';
    ctx.lineWidth = 3;
    ctx.strokeRect(2, 2, 96, 96);
    ctx.restore();
    continue;
  }

  // Disruptive camouflage waves on tiles 16..18 for wartime camos
  if (i >= 16 && i <= 18 && (livery.includes('amt') || livery === 'navy_maritime')) {
    ctx.fillStyle = i % 2 === 0 ? pal[1] : pal[2];
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(100, 0);
    ctx.lineTo(100, 34 + rand() * 32);
    ctx.bezierCurveTo(66, 62 + rand() * 22, 34, 22 + rand() * 26, 0, 44 + rand() * 28);
    ctx.closePath();
    ctx.fill();
  }

  // Aeroflot cheatline on tile 18 when aeroflot_silver
  if (i === 18 && livery === 'aeroflot_silver') {
    ctx.fillStyle = '#f2f5f7';
    ctx.fillRect(0, 0, 100, 100);
    ctx.fillStyle = '#1f4f8e';
    ctx.fillRect(30, 0, 40, 100);
    ctx.fillStyle = '#c42820';
    ctx.fillRect(74, 0, 6, 100);
  }

  // Subtle surface grain & weathering
  for (let j = 0; j < (decal ? 0 : 650); j++) {
    ctx.fillStyle = rand() < 0.5 ? 'rgba(240,244,230,0.055)' : 'rgba(18,22,24,0.065)';
    ctx.fillRect(rand() * 98, rand() * 98, 1 + rand() * 3, 1 + rand() * 2);
  }

  // Panel lines & rivets on airframe skin tiles
  if ([0, 1, 2, 3, 7, 16, 17, 18, 19].includes(i)) {
    ctx.strokeStyle = 'rgba(16, 22, 25, 0.36)';
    ctx.lineWidth = 1.5;
    ctx.strokeRect(3, 3, 94, 94);
    ctx.beginPath();
    ctx.moveTo(3, 50); ctx.lineTo(97, 50);
    ctx.moveTo(50, 3); ctx.lineTo(50, 97);
    ctx.stroke();
    for (let r = 8; r < 94; r += 10) {
      ctx.fillStyle = 'rgba(15, 19, 20, 0.42)';
      ctx.fillRect(r, 6, 1.8, 1.8);
      ctx.fillRect(r, 92, 1.8, 1.8);
      ctx.fillRect(6, r, 1.8, 1.8);
      ctx.fillRect(92, r, 1.8, 1.8);
    }
  }

  // Corrugated skin (TB-3 / control surface ribs) or radiator grille
  if (i === 19 || (is('tb3') && [0, 1, 3, 16, 17].includes(i))) {
    for (let y0 = 4; y0 < 98; y0 += 6) {
      ctx.fillStyle = 'rgba(15, 20, 22, 0.26)';
      ctx.fillRect(0, y0, 100, 2);
      ctx.fillStyle = 'rgba(245, 250, 252, 0.16)';
      ctx.fillRect(0, y0 + 2, 100, 1.5);
    }
  }
  if (i === 22) {
    for (let y0 = 6; y0 < 94; y0 += 7) {
      ctx.fillStyle = '#0d1113';
      ctx.fillRect(6, y0, 88, 4);
      ctx.fillStyle = '#626c70';
      ctx.fillRect(6, y0 + 4, 88, 1.5);
    }
  }

  // Soviet Red Star insignia tiles (20 & 21)
  if (i === 20 || i === 21) {
    if (!livery.startsWith('aeroflot')) drawRedStar(50, 50, 34);
    else {
      ctx.fillStyle = '#1f4f8e';
      ctx.fillRect(10, 42, 80, 16);
      ctx.fillStyle = '#f4f4ee';
      ctx.font = 'bold 20px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('СССР', 50, 56);
    }
  }

  // Board number / CCCP registration (tile 23)
  if (i === 23) {
    ctx.fillStyle = livery === 'aeroflot_silver' ? '#1d3557' : /silver|winter|rednose/.test(livery) ? '#b3261c' : '#f0ece1';
    ctx.strokeStyle = '#15181a';
    ctx.lineWidth = 2;
    ctx.textAlign = 'center';
    if (livery.startsWith('aeroflot')) {
      ctx.font = 'bold 24px sans-serif';
      ctx.fillText('Л-' + String(1400 + idx * 17), 50, 58);
    } else {
      ctx.font = 'bold 58px sans-serif';
      const num = String(11 + ((idx * 7) % 88));
      ctx.strokeText(num, 50, 70);
      ctx.fillText(num, 50, 70);
    }
  }

  // Illuminated Soviet cockpit dial face (tile 24)
  if (i === 24) {
    ctx.fillStyle = '#121618';
    ctx.beginPath(); ctx.arc(50, 50, 44, 0, pi * 2); ctx.fill();
    ctx.strokeStyle = '#8b959a'; ctx.lineWidth = 4; ctx.stroke();
    for (let k = 0; k < 12; k++) {
      const a = (k * pi) / 6;
      ctx.fillStyle = '#ebe7d8';
      ctx.fillRect(48.5 + 33 * cos(a), 48.5 + 33 * sin(a), 3, 3);
    }
    ctx.strokeStyle = '#f2c14e'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(50, 50); ctx.lineTo(50 + 24 * cos(-0.9), 50 + 24 * sin(-0.9)); ctx.stroke();
  }
  ctx.restore();
}

const tex = new Texture({ name: id + '.png', width: 512, height: 512 }).fromDataURL(cv.toDataURL()).add(false);

const groups = {};
let g = null, count = 0;
function bone(name, x = 0, y = 0, z = 0) {
  g = groups[name] || (groups[name] = new Group({ name, origin: v(x, y, z) }).init());
  return g;
}
function paintFace(f, i) {
  const u = (i % 5) * 100, w = floor(i / 5) * 100;
  f.uv = [u + 2, w + 2, u + 98, w + 98];
  f.texture = tex.uuid;
}
function box(name, i, x, y, z, w, h, d, rot = [0, 0, 0]) {
  const c = new Cube({
    name: name + '_' + (++count),
    from: v(x + w / 2, y - h / 2, z + d / 2),
    to: v(x - w / 2, y + h / 2, z - d / 2),
    origin: v(x, y, z),
    rotation: [-rot[0], rot[1], -rot[2]],
    autouv: 0,
    box_uv: false
  }).addTo(g).init();
  for (const f of Object.values(c.faces)) paintFace(f, i);
  return c;
}
// Marking plate: only the listed faces are textured, the rest of the plate is not drawn.
function mark(name, i, x, y, z, w, h, d, rot, faces) {
  const c = box(name, i, x, y, z, w, h, d, rot);
  for (const [k, f] of Object.entries(c.faces)) if (!faces.includes(k)) f.texture = null;
  return c;
}
// Flat glazing panel from explicit corners, always assigned to the last-drawn glass group.
function pane(label, pts) {
  const mesh = new Mesh({ name: label + '_' + (++count), vertices: {} }).addTo(groups.glass).init();
  const keys = pts.map(q => mesh.addVertices(v(...q))[0]);
  const f = new MeshFace(mesh, { vertices: keys, texture: tex.uuid });
  [[202, 202], [298, 202], [298, 298], [202, 298]].forEach((q, j) => { f.uv[keys[j]] = q; });
  mesh.addFaces(f);
}
// Open annular duct: outer skin, rounded lip, inner wall and a dark face set back inside.
function duct(label, col, x, y, z, ro, ri, depth, sy = 1) {
  const m = 16, mesh = new Mesh({ name: label + '_' + (++count), vertices: {} }).addTo(g).init();
  const ring = (rad0, t) => Array.from({ length: m }, (_, j) => {
    const a = ((2 * j + 1) * pi) / m, q = rad0 / cos(pi / m);
    return mesh.addVertices(v(x + q * cos(a), y + q * sin(a) * sy, t))[0];
  });
  const dir = depth > 0 ? 1 : -1;
  const rs = [ring(ro, z - depth), ring(ro * 0.985, z - 0.05 * dir), ring((ro + ri) / 2, z), ring(ri, z - 0.05 * dir), ring(ri * 0.94, z - depth * 0.92)];
  const face = (keys, tile) => {
    const u = (tile % 5) * 100 + 2, w = floor(tile / 5) * 100 + 2;
    const f = new MeshFace(mesh, { vertices: dir > 0 ? keys : keys.slice().reverse(), texture: tex.uuid });
    keys.forEach((k, j) => { f.uv[k] = [u + ((j === 1 || j === 2) ? 96 : 0), w + (j > 1 ? 96 : 0)]; });
    mesh.addFaces(f);
  };
  for (let n = 0; n < 4; n++) for (let j = 0; j < m; j++) {
    const k = (j + 1) % m;
    face([rs[n][j], rs[n][k], rs[n + 1][k], rs[n + 1][j]], n === 3 ? 6 : col);
  }
  for (let j = 1; j < m - 1; j++) face([rs[4][0], rs[4][j], rs[4][j + 1]], 6);
}
function link(label, i, a, b, r, d = r) {
  const pa = new THREE.Vector3(...v(...a));
  const qb = new THREE.Vector3(...v(...b)).sub(pa);
  const len = qb.length() / 16;
  if (len < 0.002) return null;
  const rot = new THREE.Euler().setFromQuaternion(
    new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), qb.clone().normalize()), 'ZYX'
  );
  // Note: rot is already in Blockbench world frame, so set Cube rotation directly
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, mz = (a[2] + b[2]) / 2;
  const c = new Cube({
    name: label + '_' + (++count),
    from: v(mx + r / 2, my - len / 2, mz + d / 2),
    to: v(mx - r / 2, my + len / 2, mz - d / 2),
    origin: v(mx, my, mz),
    rotation: [rot.x * deg, rot.y * deg, rot.z * deg],
    autouv: 0,
    box_uv: false
  }).addTo(g).init();
  for (const f of Object.values(c.faces)) paintFace(f, i);
  return c;
}

// Watertight outward-wound lofted elliptical/super-elliptical mesh along 'z', 'x', or 'y'.
// Each station: [t, centerA, centerB, radA, radB, tileOverride?, bellyFlat?]
function hull(label, ax, rawStations, col = 0, m = 14, power = 1.0, dropNoseY = null) {
  const mesh = new Mesh({ name: label + '_' + (++count), vertices: {} }).addTo(g).init();
  let glazed = null;
  const swap = ax === 'z' && is('tb3');
  function addFace(keys, tile) {
    if (tile === 12) {
      glazed = glazed || new Mesh({ name: label + '_glazing_' + (++count), vertices: {} }).addTo(groups.glass).init();
      const own = keys.map(k => glazed.addVertices(mesh.vertices[k].slice())[0]);
      const f = new MeshFace(glazed, { vertices: own, texture: tex.uuid });
      own.forEach((k, j) => { f.uv[k] = [202 + ((j === 1 || j === 2) ? 96 : 0), 202 + (j > 1 ? 96 : 0)]; });
      glazed.addFaces(f);
      return;
    }
    const u = (tile % 5) * 100 + 2, w = floor(tile / 5) * 100 + 2;
    const f = new MeshFace(mesh, { vertices: keys, texture: tex.uuid });
    keys.forEach((k, j) => {
      const a = (j === 1 || j === 2) ? 96 : 0, b = j > 1 ? 96 : 0;
      f.uv[k] = [u + (swap ? b : a), w + (swap ? a : b)];
    });
    mesh.addFaces(f);
  }
  const spow = (val, p) => Math.sign(val) * Math.pow(abs(val), p);
  const stations = rawStations.slice().sort((s1, s2) => s1[0] - s2[0]);
  let old = null;
  for (const st of stations) {
    const [t, a, b, r, h, stCol = col, vKeel = 0] = st;
    const ring = [];
    const scale = 1 / cos(pi / m);
    for (let j = 0; j < m; j++) {
      const theta = ((2 * j + 1) * pi) / m;
      const ct = cos(theta), stSin = sin(theta);
      let u = a + r * spow(ct, power) * scale;
      let w = b + h * spow(stSin, power) * scale;
      // Optional flying-boat V-chine keel shaping on lower half (stSin < 0)
      if (vKeel > 0 && stSin < -0.05) {
        const keelFactor = pow(abs(stSin), 1.6);
        u = a + (u - a) * (1 - 0.42 * vKeel * keelFactor);
        w -= vKeel * 0.22 * keelFactor;
      }
      if (dropNoseY !== null && w > dropNoseY) {
        w = dropNoseY + (w - dropNoseY) * 0.12;
      }
      ring.push(mesh.addVertices(ax === 'z' ? v(u, w, t) : ax === 'x' ? v(t, w, -u) : v(w, t, u))[0]);
    }
    for (let j = 0; j < m; j++) {
      const k = (j + 1) % m;
      let tile = typeof stCol === 'function' ? stCol(j) : stCol;
      const isBelly = ax !== 'y' && stSinAt(j, m) < -0.22;
      if (isBelly && [0, 1, 16, 17, 18, 20, 21].includes(tile)) tile = 3;
      if (old) addFace([old[j], old[k], ring[k], ring[j]], tile);
      else if (j > 0 && k > 0) addFace([ring[0], ring[k], ring[j]], typeof stCol === 'function' ? skinMain : stCol);
    }
    old = ring;
  }
  for (let j = 1; j < m - 1; j++) addFace([old[0], old[j], old[j + 1]], typeof stations.at(-1)[5] === 'function' ? skinMain : stations.at(-1)[5] ?? col);
  if (!Object.keys(mesh.faces).length) mesh.remove();
  return mesh;
}
function pow(a, b) { return Math.pow(a, b); }
function stSinAt(j, m) { return sin(((2 * j + 1) * pi) / m); }
function drum(label, c, x, y, z, r, d, ax = 'z', r2 = r, segs = 16) {
  const [t, a, b] = ax === 'z' ? [z, x, y] : ax === 'x' ? [x, -z, y] : [y, z, x];
  return hull(label, ax, [[t - d / 2, a, b, r, r, c], [t + d / 2, a, b, r2, r2, c]], c, segs);
}

// ---------------------------------------------------------------------------
// GEOMETRY PARAMETERS & COMPARTMENT LAYOUT
// ---------------------------------------------------------------------------
// Swept tails overhang the fuselage: the hull ends earlier so the overall length stays true.
const tailZ = N - L + (is('la15') ? 0.94 : arch === 'swept_jet' ? 1.18 : is('il28') ? 1.42 : 0);
const isTransport = S.subtab === 'transport';
const isHeavy = W >= 28 || Q >= 6;
const isBiplane = arch === 'gull_biplane' || arch === 'parasol_biplane';
const isOpenCockpit = arch === 'gull_biplane' || (arch === 'parasol_biplane' && !is('an2')) || arch === 'stubby_radial' || arch === 'open_mono_trainer' || is('tb3');
const isTwinFin = is('pe2', 'pe3', 'tu2', 'be6');
const isTTail = arch === 'swept_jet';
const isPodBoom = arch === 'pod_boom_jet';
const wideCabin = (Q >= 4 && B >= 1.55) || is('tb3');

const bodyRx = B * 0.50;
const bodyRy = B * (seaplane ? 0.62 : isTransport ? 0.56 : 0.54);
const wingRootY = Y + A;
const stepZ = isTransport ? 1.08 : Q > 4 ? 1.02 : 0.92;
const rows = ceil(Q / (wideCabin ? 2 : 1));
const cabFront = min(N - (jet ? 0.85 : 0.45), P + 0.82);
const cabEnd = max(tailZ + L * 0.24, P - (rows - 1) * stepZ - 0.58);
const floorY = Y - bodyRy * (isTransport ? 0.56 : 0.62);
const cabW = wideCabin ? B * 0.82 : B * 0.72;
const tall = is('an2') ? 0.30 : 0;   // the An-2 flight deck and upper wing stand above the big cowling
const canopyTop = tall + (isTransport ? Y + bodyRy * 0.98 : Y + bodyRy + (isHeavy ? 0.42 : Q >= 2 ? 0.40 : 0.34));
const empY = seaplane ? Y + bodyRy * 0.55 : isPodBoom ? Y + bodyRy * 0.26 : Y + bodyRy * 0.20;

const seats = [];
const muzzles = [];
const exhausts = [];

// Ground-plane exact wheel Y helper when pitched by -pitch around X:
// y_world = y * cos(pitch) + z * sin(pitch) => y = (radius - z * sin(pitch)) / cos(pitch)
const cosP = cos(pitch * rad), sinP = sin(pitch * rad);
const groundY = (r, z) => (r - z * sinP) / max(0.85, cosP);

// ===========================================================================
// 1. FUSELAGE & HULL (WATERTIGHT FORE, MID, AFT & BOAT CHINES / POD-BOOM)
// ===========================================================================
bone('glass');
bone('body');

const glazedNose = is('sb', 'db3', 'il4', 'pe2', 'pe8', 'tu2', 'tu4', 'il28', 'mbr2', 'pby5', 'be6');
const redNose = livery === 'vvs_jet_rednose' || is('yak3', 'la7');
const skinMain = livery === 'aeroflot_silver' ? 0 : (livery.includes('amt') || livery === 'navy_maritime') ? 16 : 0;

// Airliner side: cheatline below, real window openings between pillars above.
const line = j => (j === 15 || j === 7) && livery === 'aeroflot_silver' ? 18 : skinMain;
const portholes = j => (j === 0 || j === 6) ? 12 : line(j);
// Rounded nose from the cabin to the tip instead of a straight cone.
function dome(label, z0, z1, cy0, cy1, rx, ry, tile, tip, drop = null, tipK = 0.16, power = 0.96) {
  hull(label, 'z', [0, 0.28, 0.52, 0.72, 0.87, 0.96, 1].map((t, k) => {
    const q = max(tipK, sqrt(max(0, 1 - Math.pow(t, 2.1))));
    return [z0 + (z1 - z0) * t, 0, cy0 + (cy1 - cy0) * t, rx * q, ry * q, k === 0 ? skinMain : k > 4 ? tip : tile, 0];
  }), skinMain, 16, power, drop);
}

if (seaplane) {
  // Stepped V-bottom flying-boat hull reaching keel Y ~ 0.02
  const keelDrop = Y - bodyRy - 0.215;
  const hullCy = Y - keelDrop * 0.45;
  const hullRy = bodyRy + keelDrop * 0.52;
  const stepPos = -0.35;
  hull('boat_stern', 'z', [
    [tailZ + 0.12, 0, empY + 0.12, 0.10, 0.16, 1, 0.3],
    [tailZ + L * 0.18, 0, empY, B * 0.24, hullRy * 0.44, skinMain, 0.6],
    [stepPos - 1.8, 0, hullCy + 0.22, B * 0.44, hullRy * 0.78, skinMain, 0.85],
    [stepPos + 0.04, 0, hullCy + 0.16, B * 0.49, hullRy * 0.88, skinMain, 0.95]
  ], skinMain, 16, 0.86);
  // Forward planing bottom (deeper step!) + bow
  hull('boat_fore', 'z', [
    [stepPos - 0.04, 0, hullCy, B * 0.51, hullRy, skinMain, 1.0],
    [cabEnd, 0, hullCy, B * 0.52, hullRy, 17, 1.0],
    ...[0, 0.3, 0.55, 0.76, 0.91, 1].map(t => {
      const q = max(0.2, sqrt(1 - Math.pow(t, 2.2)));
      return [cabFront + (N - cabFront) * t, 0, hullCy + (Y + 0.26 - hullCy) * t, B * 0.51 * q, hullRy * 0.97 * q,
        !t ? skinMain : t > 0.7 && glazedNose && !is('pby5') ? 12 : t > 0.95 ? 1 : 17, 0.95 - 0.5 * t];
    })
  ], skinMain, 16, 0.86, Y + 0.42);
  // Spray chines along forward boat hull
  for (const s of sides) {
    link('spray_chine', 2, [s * B * 0.475, hullCy - hullRy * 0.30, stepPos], [s * B * 0.465, hullCy - hullRy * 0.26, cabFront], 0.12, 0.055);
  }
} else if (isPodBoom) {
  // Pod-and-boom early Soviet turbojet (MiG-9, Yak-15, Yak-17, Yak-23):
  // Open nose intake -> deep forward jet pod -> stepped under-fuselage exhaust -> slender tailboom!
  const stepNozzleZ = is('mig9') ? -0.85 : -0.45;
  const boomY = Y + bodyRy * 0.24;
  hull('jet_tailboom', 'z', [
    [tailZ + 0.10, 0, boomY + 0.06, 0.09, 0.12, 1],
    [tailZ + L * 0.18, 0, boomY + 0.03, B * 0.22, bodyRy * 0.38, skinMain],
    [stepNozzleZ - 0.55, 0, boomY, B * 0.36, bodyRy * 0.54, skinMain],
    [cabFront + 0.15, 0, boomY, B * 0.45, bodyRy * 0.62, skinMain]
  ], skinMain, 16, 0.95);
  hull('jet_forepod', 'z', [
    [stepNozzleZ, 0, Y - bodyRy * 0.14, B * 0.48, bodyRy * 0.92, 5],
    [cabFront, 0, Y - bodyRy * 0.06, B * 0.51, bodyRy * 0.98, skinMain],
    [N - 0.75, 0, Y, B * 0.47, bodyRy * 0.88, redNose ? 9 : 1],
    [N - 0.42, 0, Y, B * 0.39, bodyRy * 0.76, redNose ? 9 : 7]
  ], skinMain, 16, 0.95, floorY + 0.84);
  // Intake lip & recessed splitter / compressor face
  duct('intake_duct', redNose ? 9 : 7, 0, Y, N, B * 0.40, B * 0.32, 0.50);
  if (is('mig9')) {
    box('intake_splitter', 7, 0, Y, N - 0.27, 0.055, B * 0.66, 0.40);
    for (const s of sides) {
      drum('nozzle_pod', 14, s * B * 0.20, Y - bodyRy * 0.46, stepNozzleZ - 0.06, 0.19, 0.42);
      drum('nozzle_core', 6, s * B * 0.20, Y - bodyRy * 0.46, stepNozzleZ - 0.26, 0.14, 0.06);
      exhausts.push([s * B * 0.20, Y - bodyRy * 0.46, stepNozzleZ - 0.32]);
    }
  } else {
    drum('nozzle_pod', 14, 0, Y - bodyRy * 0.42, stepNozzleZ - 0.08, 0.25, 0.48);
    drum('nozzle_core', 6, 0, Y - bodyRy * 0.42, stepNozzleZ - 0.30, 0.19, 0.06);
    exhausts.push([0, Y - bodyRy * 0.42, stepNozzleZ - 0.35]);
  }
  // Heat shield under tailboom behind nozzle
  box('heat_shield', 7, 0, boomY - bodyRy * 0.52, stepNozzleZ - 0.95, B * 0.42, 0.045, 1.55);
} else {
  // Standard / Swept-jet / Bomber / Transport continuous fuselage:
  // Aft fuselage from tailcone to cabEnd (overlapping 6 cm into mid-section so zero seam!)
  const aftEndR = jet && isTTail ? B * 0.34 : 0.09;
  const aftEndH = jet && isTTail ? bodyRy * 0.62 : 0.12;
  hull('aft_fuselage', 'z', [
    [tailZ + (jet && isTTail ? 0.22 : 0.12), 0, jet && isTTail ? Y : empY, aftEndR, aftEndH, jet && isTTail ? 14 : 1],
    [tailZ + L * 0.16, 0, jet && isTTail ? Y + 0.02 : empY, B * 0.26, bodyRy * 0.52, skinMain],
    [tailZ + L * 0.30, 0, Y + bodyRy * 0.08, B * 0.38, bodyRy * 0.74, skinMain],
    [cabEnd - 0.22, 0, Y, B * 0.48, bodyRy * 0.96, 17],
    [cabEnd + 0.06, 0, Y, bodyRx, bodyRy, skinMain]
  ], skinMain, 16, is('tb3') ? 0.55 : 0.96);

  // Mid fuselage section: full circular barrel up to cabin crown on airliners (with window band!), lower cradle on fighters
  if (arch === 'airliner') {
    const deckBack = P - 0.62;
    const span = deckBack + 0.12 - (cabEnd - 0.04), nWin = max(4, round(span / 0.95));
    const st = [[cabEnd - 0.04, 0, Y, bodyRx, bodyRy, line]];
    for (let k = 0; k < nWin; k++) {
      const z0 = cabEnd - 0.04 + ((k + 0.28) * span) / nWin, z1 = z0 + (0.46 * span) / nWin;
      st.push([z0, 0, Y, bodyRx, bodyRy, line], [z1, 0, Y, bodyRx, bodyRy, portholes]);
    }
    st.push([deckBack + 0.12, 0, Y, bodyRx, bodyRy, line]);
    hull('airliner_barrel', 'z', st, skinMain, 16, 0.98);
    hull('flightdeck_cradle', 'z', [
      [deckBack - 0.04, 0, Y - bodyRy * 0.14, bodyRx * 0.99, bodyRy * 0.84, skinMain],
      [cabFront + 0.06, 0, Y - bodyRy * 0.14, bodyRx * 0.97, bodyRy * 0.82, skinMain]
    ], skinMain, 16, 0.98, floorY + 0.64);
  } else {
    hull('mid_fuselage', 'z', [
      [cabEnd - 0.04, 0, Y - bodyRy * 0.12, bodyRx * 0.99, bodyRy * 0.88, skinMain],
      [(cabEnd + cabFront) * 0.5, 0, Y - bodyRy * 0.10, bodyRx, bodyRy * 0.90, skinMain],
      [cabFront + 0.06, 0, Y - bodyRy * 0.10, bodyRx * 0.98, bodyRy * 0.88, skinMain]
    ], skinMain, 16, is('tb3') ? 0.55 : 0.96, floorY + 0.60);
  }

  // Forebody from cabFront to nose cap / cowling / intake
  const noseMotor = !jet && (E % 2 === 1);
  const inlineNose = noseMotor && S.audio_kind.includes('inline') && !is('p39');
  const noseCapZ = noseMotor ? N - 0.34 : N - (isTTail ? 0.44 : 0.0);
  const noseEndRx = isTTail ? B * 0.345 : glazedNose ? B * 0.22 : noseMotor ? (inlineNose ? B * 0.26 : is('po2', 'ut1', 'ut2') ? B * 0.27 : B * 0.46) : 0.09;
  const noseEndRy = isTTail ? B * 0.345 : glazedNose ? bodyRy * 0.28 : noseMotor ? (inlineNose ? bodyRy * 0.36 : is('po2', 'ut1', 'ut2') ? bodyRy * 0.50 : bodyRy * 0.84) : 0.11;
  if (!noseMotor && !isTTail) {
    dome('forebody', cabFront - 0.05, N, Y - (isTransport ? bodyRy * 0.06 : 0), Y - bodyRy * (is('tb3') ? 0 : 0.16), bodyRx * 0.99, bodyRy * (isTransport ? 0.90 : 0.96),
      glazedNose ? 12 : 17, glazedNose ? 12 : 1, isTransport ? floorY + 0.86 : glazedNose ? null : floorY + 0.86, is('tb3') ? 0.55 : 0.16, is('tb3') ? 0.58 : 0.96);
  } else hull('forebody', 'z', [
    [cabFront - 0.05, 0, Y, bodyRx * 0.99, bodyRy * 0.96, skinMain],
    [(cabFront + noseCapZ) * 0.5, 0, Y - (inlineNose ? 0.04 : 0), bodyRx * ( glazedNose ? 0.88 : 0.92), bodyRy * 0.90, glazedNose ? 12 : 17],
    [noseCapZ, 0, Y - (inlineNose ? 0.06 : 0), noseEndRx, noseEndRy, glazedNose ? 12 : redNose ? 9 : 1]
  ], skinMain, 16, is('tb3') ? 0.58 : 0.96, glazedNose || isTransport ? null : floorY + 0.86);

  if (isTTail) {
    // Swept-wing jet circular nose intake + rear jet exhaust nozzle (MiG-15, MiG-15bis, La-15)
    duct('jet_intake', redNose ? 9 : 7, 0, Y, N, B * 0.355, B * 0.285, 0.52);
    box('intake_splitter', 7, 0, Y, N - 0.27, 0.05, B * 0.58, 0.40);
    duct('jet_tailpipe', 14, 0, Y, tailZ, B * 0.31, B * 0.25, -0.46);
    drum('turbine_cone', 5, 0, Y, tailZ + 0.32, B * 0.03, 0.34, 'z', B * 0.12);
    exhausts.push([0, Y, tailZ - 0.04]);
    if (is('mig15bis')) {
      for (const s of sides) box('airbrake', 9, s * B * 0.33, Y, tailZ + 0.85, 0.045, 0.42, 0.72, [0, s * 4, 0]);
    }
  }
}

// ===========================================================================
// 2. SEALED COCKPIT, INSTRUMENT PANEL, ANIMATED CONTROLS & CABIN INTERIOR
// ===========================================================================
const cabLen = cabFront - cabEnd;
const cabMid = (cabFront + cabEnd) * 0.5;
box('cabin_floor', 15, 0, floorY, cabMid, cabW + 0.06, 0.09, cabLen + 0.10);
box('fwd_bulkhead', 8, 0, floorY + 0.42, cabFront + 0.02, cabW + 0.04, 0.84, 0.09);
box('aft_bulkhead', 8, 0, floorY + 0.48, cabEnd - 0.02, cabW + 0.04, 0.96, 0.09);

for (const s of sides) {
  const sx = s * cabW * 0.50;
  box('cockpit_wall', 8, sx, floorY + 0.32, cabMid, 0.085, 0.64, cabLen + 0.08);
  box('coaming_rail', 5, sx, floorY + 0.65, cabMid, 0.095, 0.065, cabLen + 0.06);
}

// Canopy framing or open-cockpit windscreens + headrest spine
const hasRazorback = is('yak1', 'yak7', 'lagg3', 'la5');
if (!isOpenCockpit) {
  if (hasRazorback) {
    hull('razorback_spine', 'z', [
      [tailZ + L * 0.28, 0, Y + bodyRy * 0.52, B * 0.14, 0.16, skinMain],
      [P - 0.45, 0, (Y + canopyTop) * 0.52, B * 0.32, (canopyTop - Y) * 0.62, skinMain]
    ], skinMain, 10);
  }
  const frameEnd = isTransport ? P - 0.65 : hasRazorback ? P - 0.48 : cabEnd;
  const frameSpan = cabFront - frameEnd;
  const nArches = isTransport ? 2 : is('yak3', 'yak9', 'la5fn', 'la7', 'la9', 'la11', 'mig15', 'mig15bis', 'la15', 'yak23', 'su9_46') ? 2 : 3;
  for (const s of sides) {
    const sx = s * cabW * 0.49;
    for (let j = 0; j <= nArches; j++) {
      const fz = frameEnd + (frameSpan * j) / nArches;
      const topZ = fz + (j === nArches ? -0.34 : j === 0 ? 0.16 : 0);
      link('canopy_arch', 2, [sx, floorY + 0.65, fz], [sx * 0.74, canopyTop, topZ], 0.048);
      if (s > 0) box('canopy_crossbar', 2, 0, canopyTop, topZ, cabW * 0.76, 0.046, 0.046);
    }
    link('canopy_top_rail', 2, [sx * 0.74, canopyTop, frameEnd + 0.16], [sx * 0.74, canopyTop, cabFront - 0.34], 0.048);
  }
  if (isTransport) {
    // Solid transport fuselage roof over passenger cabin, leaving glazed flight-deck windscreen forward!
    const deckBack = P - 0.65;
    if (arch !== 'airliner') hull('cabin_roof', 'z', [
      [cabEnd - 0.06, 0, canopyTop - 0.25, cabW * 0.52, 0.34, skinMain],
      [deckBack + 0.05, 0, canopyTop - 0.22, cabW * 0.52, 0.36, skinMain]
    ], skinMain, 12);
    // Side cabin windows & surrounds along passenger compartment
    const winCount = max(4, round((deckBack - cabEnd) / 1.05));
    for (const s of sides) {
      for (let wIdx = 0; wIdx < (arch === 'airliner' ? 0 : winCount); wIdx++) {
        const wz = cabEnd + 0.55 + wIdx * ((deckBack - cabEnd - 0.9) / max(1, winCount - 1));
        box('cabin_pillar', skinMain, s * (cabW * 0.50), floorY + 0.98 + tall / 2, wz - 0.44, 0.09, 0.68 + tall, 0.42);
      }
      const doorZ = cabEnd + (arch === 'airliner' ? 1.05 : 0.85), doorX = arch === 'airliner' ? bodyRx - 0.005 : cabW * 0.52;
      if ((is('c47') && s > 0) || (!is('c47') && s < 0)) {
        box('cargo_door_frame', 2, s * (doorX + 0.02), floorY + (arch === 'airliner' ? 0.55 : 0.76), doorZ, 0.05, arch === 'airliner' ? 0.72 : 1.32, is('c47') ? 1.55 : 0.95);
        box('door_handle', 7, s * (doorX + 0.06), floorY + 0.72, doorZ + 0.28, 0.06, 0.06, 0.16);
      }
    }
    if (is('c47')) drum('astrodome', 12, 0, canopyTop + 0.12, P - 0.95, 0.24, 0.18, 'y', 0.16, 12);
  }
} else {
  // Open-cockpit windscreens & padded leather cockpit rim + headrest fairing
  for (let cIdx = 0; cIdx < min(Q, 2); cIdx++) {
    const cz = P - cIdx * stepZ;
    box('cockpit_padding', 10, 0, floorY + 0.68, cz - 0.28, cabW * 0.88, 0.10, 0.14);
    box('open_windscreen_frame', 5, 0, floorY + 0.80, cz + 0.44, cabW * 0.76, 0.46, 0.035, [-18, 0, 0]);
  }
  if (is('i16', 'ut1', 'i15', 'i153')) {
    hull('headrest_fairing', 'z', [
      [P - 1.35, 0, floorY + 0.66, 0.06, 0.08, skinMain],
      [P - 0.28, 0, floorY + 0.78, cabW * 0.28, 0.26, skinMain]
    ], skinMain, 10);
  }
}

// Dorsal defensive turrets on Su-2, DB-3, Il-4, Pe-8, Tu-4, PBY-5A, Be-6
if (is('su2', 'db3', 'il4', 'pe8', 'tu4', 'be6')) {
  const tz = is('su2') ? P - 1.05 : P - 1.85;
  drum('dorsal_turret_ring', 5, 0, canopyTop - 0.08, tz, 0.44, 0.16, 'y', 0.42, 14);
  drum('dorsal_turret_cupola', 12, 0, canopyTop + 0.14, tz, 0.40, 0.32, 'y', 0.24, 14);
  link('turret_gun', 5, [0, canopyTop + 0.16, tz - 0.15], [0, canopyTop + 0.24, tz - 0.95], 0.045);
}
if (is('pby5')) {
  for (const s of sides) {
    drum('waist_blister', 12, s * (B * 0.48), Y + 0.18, P - 3.60, 0.46, 0.24, 'x', 0.26, 12);
  }
}
if (is('il28', 'tu4', 'be6')) {
  box('tail_gunner_glazing', 12, 0, empY + 0.22, tailZ + 0.32, 0.54, 0.56, 0.58);
  for (const s of sides) link('tail_cannon', 5, [s * 0.09, empY + 0.16, tailZ + 0.18], [s * 0.09, empY + 0.16, tailZ - 0.46], 0.042);
}

// Translucent glazing group
bone('glass');
if (!isOpenCockpit) {
  const glassEnd = isTransport || hasRazorback ? P - (isTransport ? 0.65 : 0.48) : cabEnd;
  const x0 = cabW * 0.49, x1 = x0 * 0.74, yb = floorY + 0.64, yt = canopyTop;
  const zf = cabFront, zft = cabFront - 0.34, zr = glassEnd, zrt = glassEnd + 0.16;
  for (const s of sides) pane('side_glazing', [[s * x0, yb, zf], [s * x1, yt, zft], [s * x1, yt, zrt], [s * x0, yb, zr]]);
  pane('canopy_top_glass', [[x1, yt, zft], [-x1, yt, zft], [-x1, yt, zrt], [x1, yt, zrt]]);
  pane('front_windscreen', [[x0, yb, zf], [-x0, yb, zf], [-x1, yt, zft], [x1, yt, zft]]);
  if (!isTransport) pane('rear_canopy_glass', [[x0, yb, zr], [x1, yt, zrt], [-x1, yt, zrt], [-x0, yb, zr]]);
  if (isTransport && arch !== 'airliner') {
    for (const s of sides) {
      box('cabin_window_strip', 12, s * (cabW * 0.50 + 0.01), floorY + 1.02 + tall / 2, ((P - 0.75) + cabEnd) * 0.5, 0.022, 0.38 + tall, max(0.8, (P - 0.75) - cabEnd - 0.4));
    }
  }
} else {
  for (let cIdx = 0; cIdx < min(Q, 2); cIdx++) {
    const cz = P - cIdx * stepZ;
    box('open_windscreen_pane', 12, 0, floorY + 0.88, cz + 0.445, cabW * 0.70, 0.30, 0.050, [-18, 0, 0]);
  }
}

// Seats, Crew Stations, Cargo Crates, Instrument Panel & Animated Controls
bone('cockpit');
let pilotX = 0, pilotZ = P;
for (let j = 0; j < Q; j++) {
  const row = floor(j / (wideCabin ? 2 : 1));
  const sz = P - row * stepZ;
  const sx = wideCabin ? (j % 2 === 0 ? 1 : -1) * (cabW * 0.26) : 0;
  if (j === 0) { pilotX = sx; pilotZ = sz; }
  seats.push([round(sx * 10000) / 10000, round((floorY + 0.08) * 10000) / 10000, round(sz * 10000) / 10000]);

  box('cushion', 10, sx, floorY + 0.14, sz, 0.50, 0.22, 0.46);
  box('seat_back', 10, sx, floorY + 0.46, sz - 0.24, 0.48, 0.64, 0.085, [6, 0, 0]);
  for (const s of sides) {
    box('harness', 13, sx + s * 0.14, floorY + 0.49, sz - 0.19, 0.05, 0.54, 0.025, [6, 0, 0]);
  }

  // Flight-deck instruments & pedals for Pilot (and Co-pilot on wide flight decks / tandem trainers)
  const hasControls = j === 0 || (wideCabin && j === 1) || (S.subtab === 'training' && j === 1 && !armed);
  if (hasControls) {
    const dashZ = sz + 0.58;
    box('instrument_panel', 4, sx, floorY + 0.68, dashZ, wideCabin ? 0.62 : cabW * 0.88, 0.36, 0.10);
    box('dash_hood', 5, sx, floorY + 0.87, dashZ - 0.02, wideCabin ? 0.64 : cabW * 0.90, 0.04, 0.15);
    if (wideCabin) box('dash_support', 4, sx, floorY + 0.60, dashZ + 0.14, 0.58, 0.20, 0.26);
    for (let a = -2; a <= 2; a++) {
      for (let b = 0; b < 2; b++) {
        const gx = sx + a * 0.11, gy = floorY + 0.60 + b * 0.14;
        drum('gauge_bezel', 7, gx, gy, dashZ - 0.055, 0.050, 0.032);
        box('gauge_face', 24, gx, gy, dashZ - 0.073, 0.078, 0.078, 0.008);
      }
    }
    if (j === 0 && armed) {
      // Reflector gunsight on coaming
      box('gunsight_base', 5, sx, floorY + 0.91, dashZ - 0.06, 0.08, 0.06, 0.12);
      box('gunsight_glass', 12, sx, floorY + 0.98, dashZ - 0.07, 0.065, 0.08, 0.015, [-32, 0, 0]);
    }
    for (const s of sides) {
      box('rudder_pedal', 5, sx + s * 0.14, floorY + 0.14, sz + 0.48, 0.14, 0.08, 0.09);
      box('pedal_bar', 7, sx + s * 0.14, floorY + 0.07, sz + 0.50, 0.04, 0.08, 0.12);
    }
  }
}

// Cargo boxes in aft hold of transports
if (isTransport) {
  box('cargo_crate_a', 15, -cabW * 0.22, floorY + 0.26, cabEnd + 0.36, 0.44, 0.42, 0.48);
  box('cargo_crate_b', 10, cabW * 0.20, floorY + 0.22, cabEnd + 0.34, 0.38, 0.34, 0.42);
}

// Animated Control Stick / Yoke ('stick') & Throttle Quadrant ('throttle')
const stickZ = pilotZ + 0.30;
bone('stick', pilotX, floorY + 0.08, stickZ);
box('stick_boot', 4, pilotX, floorY + 0.09, stickZ, 0.11, 0.07, 0.11);
box('control_column', 5, pilotX, floorY + 0.38, stickZ, 0.042, 0.58, 0.042);
if (isTransport || isHeavy) {
  box('yoke_bar', 4, pilotX, floorY + 0.67, stickZ, 0.32, 0.045, 0.045);
  for (const s of sides) box('yoke_horn', 4, pilotX + s * 0.145, floorY + 0.72, stickZ, 0.042, 0.13, 0.045);
} else {
  box('stick_grip', 4, pilotX, floorY + 0.68, stickZ, 0.052, 0.13, 0.055);
}

const throtX = pilotX + (wideCabin ? -0.28 : cabW * 0.38), throtY = floorY + 0.54, throtZ = pilotZ + 0.24;
bone('cockpit');
box('throttle_quadrant', 5, throtX, throtY - 0.04, throtZ, 0.075, 0.14, 0.24);
if (wideCabin) box('throttle_pedestal', 8, throtX, floorY + 0.24, throtZ, 0.10, 0.48, 0.22);
else box('throttle_shelf', 8, pilotX + cabW * 0.44, throtY - 0.08, throtZ, cabW * 0.14, 0.05, 0.22);
bone('throttle', throtX, throtY, throtZ);
box('throttle_arm', 7, throtX, throtY + 0.08, throtZ, 0.024, 0.17, 0.028);
box('throttle_knob', 9, throtX, throtY + 0.17, throtZ, 0.068, 0.046, 0.046);

// ===========================================================================
// 3. WINGS, GULL/BIPLANE RIGGING, SWEPT FENCES, FILLETS & AILERONS
// ===========================================================================
const rootZ = isTTail ? 0.85 : jet ? 0.35 : isTransport ? 0.45 : -0.32;
const zAt = u => rootZ - SW * u;
const yAt = u => {
  if (is('la15')) return wingRootY - u * W * 0.036; // La-15 characteristic anhedral droop!
  if (is('be6')) return u < 0.24 ? wingRootY + u * 3.1 : wingRootY + 0.744 - (u - 0.24) * 0.15; // Be-6 high gull wing!
  if (is('mig3') && u > 0.28) return wingRootY + (u - 0.28) * W * 0.042;
  return wingRootY + u * W * (isBiplane ? 0.014 : 0.026);
};
const chordAt = u => {
  const lin = C + (T - C) * u;
  const sqTip = is('la9', 'la11', 'tb3', 'an2', 'il14', 'mig15', 'mig15bis', 'la15');
  return lin * (sqTip || u < 0.90 ? 1.0 : u > 0.98 ? 0.52 : 0.88);
};

// Marking plates follow the local slope of the wing skin.
function wingStar(name, s, u, half, yF, zF, cF, k, size, top) {
  const yS = q => yF(q) + (top ? 1 : -1) * cF(q) * k, du = size / 2 / half;
  const slope = atan2(yS(u + du) - yS(u - du), size) * deg;
  mark(name, 20, s * u * half, yS(u) + (top ? 0.016 : -0.016), zF(u), size, 0.02, size, [0, 0, s * slope], [top ? 'up' : 'down']);
}
let tip = null, markLift = 0;
for (const s of sides) {
  const sideTag = s > 0 ? 'L' : 'R';
  bone('wing' + sideTag);

  if (isBiplane) {
    // Lower wing (sesquiplane shorter span on I-15/I-153/R-5/An-2!)
    const lowSpanScale = is('po2') ? 0.90 : 0.78;
    const lowY = is('an2') ? Y - bodyRy * 0.72 : Y - bodyRy * 0.58;
    const lowC = C * 0.82, lowT = T * 0.80;
    hull('lower_wing', 'x', [0.06, 0.25, 0.55, 0.88, 1.0].map((u, k) => [
      s * max(0.05, u * (W * 0.5 * lowSpanScale)),
      -(rootZ - 0.22 - SW * u),
      lowY + u * 0.18,
      (lowC + (lowT - lowC) * u) * 0.5,
      (lowC + (lowT - lowC) * u) * 0.068,
      skinMain
    ]), skinMain, 12);

    // Upper wing: true curving gull root on I-15 & I-153 vs parasol cabane wing on I-15bis, Po-2, R-5, An-2
    const upLift = is('an2') ? 1.95 + tall : is('r5') ? 1.72 : 1.44;
    const gull = arch === 'gull_biplane';
    const upY = u => gull
      ? (u < 0.22 ? (Y + bodyRy * 0.55) + (u / 0.22) * (upLift - bodyRy * 0.65) : (Y + upLift - 0.10) + (u - 0.22) * 0.08)
      : (lowY + upLift + u * 0.12);
    const upZ = u => rootZ + 0.34 - SW * u;
    hull('upper_wing', 'x', [gull ? 0.04 : 0.0, 0.12, 0.22, 0.48, 0.74, 0.92, 1.0].map((u, k) => [
      s * max(0.002, u * W * 0.5),
      -upZ(u),
      upY(u),
      chordAt(u) * 0.5,
      chordAt(u) * 0.070,
      skinMain
    ]), skinMain, 12);
    // Crisp single Soviet Red Star / CCCP insignia decal on upper & lower wing panels!
    wingStar('wing_star_top', s, 0.72, W * 0.5, upY, upZ, chordAt, 0.070, min(1.0, chordAt(0.72) * 0.52), true);
    wingStar('wing_star_bot', s, 0.68, W * 0.5 * lowSpanScale, u => lowY + u * 0.18, u => rootZ - 0.22 - SW * u, u => lowC + (lowT - lowC) * u, 0.068, lowT * 0.52, false);
    tip = [upY(0.985), upZ(0.985)];

    // Biplane interplane I-struts / N-struts & cabane struts (firmly embedded at both ends!)
    const stX = s * W * 0.31;
    const pTopF = [stX, upY(0.62) - 0.02, upZ(0.62) + 0.32];
    const pTopR = [stX, upY(0.62) - 0.02, upZ(0.62) - 0.32];
    const pBotF = [stX, lowY + 0.10, rootZ - 0.22 + 0.28];
    const pBotR = [stX, lowY + 0.10, rootZ - 0.22 - 0.28];
    link('interplane_f', 2, pBotF, pTopF, 0.065);
    link('interplane_r', 2, pBotR, pTopR, 0.065);
    link('interplane_diag', 2, pBotF, pTopR, 0.050);
    link('flying_wire', 5, [s * B * 0.40, lowY + 0.08, rootZ], pTopF, 0.022);
    if (!gull && !is('an2')) {
      for (const czOff of [-0.30, 0.34]) {
        link('cabane_strut', 2, [s * B * 0.36, Y + bodyRy * 0.55, rootZ + czOff], [s * B * 0.48, upY(0.08), upZ(0.08) + czOff], 0.058);
      }
    }
    // Aileron on upper wing
    const ahY = upY(0.76), ahZ = upZ(0.76) - chordAt(0.76) * 0.44;
    bone('aileron' + sideTag, s * W * 0.38, ahY, ahZ);
    hull('aileron_surf', 'x', [0.56, 0.76, 0.94].map(u => [
      s * u * W * 0.5, -(upZ(u) - chordAt(u) * 0.48), upY(u), chordAt(u) * 0.11, chordAt(u) * 0.032, 1
    ]), 1, 8);
  } else {
    // Monoplane main wing starting inside fuselage centerline/core with sculpted wing-root fairing!
    const startU = seaplane && (is('mbr2', 'be4', 'pby5')) ? 0.0 : 0.04;
    hull('main_wing', 'x', [startU, 0.16, 0.34, 0.54, 0.74, 0.89, 0.96, 1.0].map((u, k) => [
      s * max(0.002, u * W * 0.5),
      -zAt(u),
      yAt(u),
      chordAt(u) * 0.5,
      chordAt(u) * (is('tb3') ? 0.095 : 0.072),
      k % 2 === 1 ? 17 : skinMain
    ]), skinMain, 12);
    // Crisp single Soviet Red Star / CCCP marking on upper & lower outer wing panels!
    for (const top of [true, false])
      wingStar('wing_star_' + (top ? 'top' : 'bot'), s, isTTail ? 0.80 : 0.72, W * 0.5, yAt, zAt, chordAt, is('tb3') ? 0.095 : 0.072, min(1.9, chordAt(0.72) * 0.52), top);
    tip = [yAt(0.985), zAt(0.985)];

    // Sculpted wing-root fillet bridging fuselage side & wing root (zero wing-fuselage gap!)
    if (abs(wingRootY - Y) < bodyRy * 1.05) {
      hull('wing_fillet', 'z', [
        [zAt(0.08) - chordAt(0.08) * 0.56, s * B * 0.38, yAt(0.08) + 0.04, B * 0.14, 0.10, skinMain],
        [zAt(0.08), s * B * 0.44, (yAt(0.08) + Y) * 0.5, B * 0.22, abs(Y - yAt(0.08)) * 0.55 + 0.14, skinMain],
        [zAt(0.08) + chordAt(0.08) * 0.52, s * B * 0.38, yAt(0.08) + 0.04, B * 0.14, 0.10, skinMain]
      ], skinMain, 10);
    } else if (seaplane) {
      // Parasol pylon & wing struts for MBR-2, Be-4, PBY-5A Catalina!
      if (s > 0) {
        hull('wing_pylon', 'y', [
          [Y + bodyRy * 0.45, rootZ, 0, C * 0.46, B * 0.34, skinMain],
          [wingRootY + 0.04, rootZ, 0, C * 0.42, B * 0.22, skinMain]
        ], skinMain, 10);
      }
      if (is('pby5', 'be4', 'mbr2')) {
        for (const zOff of [-0.45, 0.45]) {
          link('parasol_strut', 2, [s * B * 0.44, Y + 0.22, rootZ + zOff], [s * W * 0.24, yAt(0.48), zAt(0.48) + zOff], 0.085);
        }
      }
    }

    // Swept-wing boundary-layer fences (MiG-15, MiG-15bis, La-15)
    if (isTTail) {
      for (const fu of [0.42, 0.66]) {
        box('wing_fence', 7, s * fu * W * 0.5, yAt(fu) + chordAt(fu) * 0.055, zAt(fu), 0.032, 0.16, chordAt(fu) * 0.94);
      }
    }
    // Underwing lattice dive brakes on Pe-2
    if (is('pe2')) {
      box('dive_brake', 9, s * W * 0.26, yAt(0.52) - 0.13, zAt(0.52) + 0.32, 1.15, 0.04, 0.26, [18, 0, 0]);
    }
    // Wingtip drop tanks on Yak-17
    if (is('yak17')) {
      hull('tip_tank', 'z', [
        [zAt(0.98) - 0.95, s * W * 0.49, yAt(0.98) - 0.06, 0.06, 0.06, 1],
        [zAt(0.98), s * W * 0.49, yAt(0.98) - 0.06, 0.17, 0.17, 9],
        [zAt(0.98) + 0.85, s * W * 0.49, yAt(0.98) - 0.06, 0.07, 0.07, 9]
      ], 1, 12);
    }
    // Outrigger wing floats on all flying boats (MBR-2, Be-4, PBY-5A, Be-6)
    if (seaplane) {
      const fu = is('pby5') ? 0.86 : 0.72;
      const fx = s * fu * W * 0.5, fz = zAt(fu), fy = 0.46;
      hull('outrigger_float', 'z', [
        [fz - 1.25, fx, fy + 0.08, 0.08, 0.10, 1, 0.5],
        [fz - 0.20, fx, fy, 0.26, 0.24, skinMain, 0.9],
        [fz + 0.95, fx, fy + 0.04, 0.22, 0.22, skinMain, 0.9],
        [fz + 1.45, fx, fy + 0.14, 0.07, 0.09, 2, 0.4]
      ], skinMain, 12);
      link('float_strut_f', 2, [fx, fy + 0.16, fz + 0.48], [fx, yAt(fu) + 0.02, fz + 0.42], 0.072);
      link('float_strut_r', 2, [fx, fy + 0.16, fz - 0.48], [fx, yAt(fu) + 0.02, fz - 0.42], 0.072);
      link('float_brace', 5, [fx, fy + 0.18, fz], [s * (fu - 0.10) * W * 0.5, yAt(fu - 0.10), zAt(fu - 0.10)], 0.048);
    }

    // Wing-root oil-cooler intakes on Yak-3 & La-7
    if (is('yak3', 'la7')) {
      box('root_intake_lip', 7, s * (B * 0.56), yAt(0.10), zAt(0.10) + chordAt(0.10) * 0.46, 0.34, 0.17, 0.18);
      box('root_intake_core', 6, s * (B * 0.56), yAt(0.10), zAt(0.10) + chordAt(0.10) * 0.53, 0.26, 0.11, 0.05);
    }

    // Hinged Aileron
    const ahZ = zAt(0.74) - chordAt(0.74) * 0.43;
    bone('aileron' + sideTag, s * W * 0.37, yAt(0.74), ahZ);
    hull('aileron_surf', 'x', [0.55, 0.74, 0.92, 0.97].map(u => [
      s * u * W * 0.5, -(zAt(u) - chordAt(u) * 0.47), yAt(u), chordAt(u) * 0.105, chordAt(u) * 0.030, 1
    ]), 1, 8);
  }

  // Wingtip navigation lights, fuselage Red Star & tactical board numbers
  bone('body');
  box('nav_light', s > 0 ? 11 : 9, s * (W * 0.5 - 0.05), tip[0], tip[1], 0.11, 0.08, 0.14);
  const fuseMarkH = min(0.64, bodyRy * 0.78);
  // Fuselage side half-width and taper at a station, for flush markings.
  const sideAt = z => {
    if (seaplane) { const a = tailZ + L * 0.18, b = -2.15; return B * (0.24 + 0.20 * min(1, max(0, (z - a) / (b - a)))); }
    const pts = isPodBoom ? [[tailZ + 0.1, 0.09], [tailZ + L * 0.18, B * 0.22], [(is('mig9') ? -1.4 : -1.0), B * 0.36], [cabFront, B * 0.45]]
      : [[tailZ, isTTail ? B * 0.34 : 0.09], [tailZ + L * 0.16, B * 0.26], [tailZ + L * 0.30, B * 0.38], [cabEnd - 0.22, B * 0.48], [cabFront, bodyRx]];
    for (let k = 1; k < pts.length; k++) if (z <= pts[k][0]) {
      const [z0, r0] = pts[k - 1], [z1, r1] = pts[k];
      return r0 + ((r1 - r0) * (z - z0)) / (z1 - z0);
    }
    return bodyRx;
  };
  if (seaplane) { const a = tailZ + L * 0.18, q = min(1, max(0, (tailZ + L * 0.3 - a) / (-2.15 - a))); markLift = (Y - (Y - bodyRy - 0.215) * 0.45 + 0.22 - empY) * q; }
  const markY = isPodBoom ? Y + bodyRy * 0.24 : isTTail ? Y + 0.02 : seaplane ? empY + markLift : Y + bodyRy * 0.10;
  const plate = (name, tile, z, size) => {
    const yaw = atan2(sideAt(z + size / 2) - sideAt(z - size / 2), size) * deg;
    mark(name, tile, s * (sideAt(z) + 0.012), markY, z, 0.02, size, size, [0, s * yaw, 0], [s > 0 ? 'west' : 'east']);
  };
  const markSz = min(isTransport ? 1.1 : 0.8, bodyRy * 0.72);
  plate('tactical_number', 23, tailZ + L * 0.33, markSz);
  if (!livery.startsWith('aeroflot')) plate('fuselage_star', 20, tailZ + L * 0.22, markSz * 0.8);
}

// ===========================================================================
// 4. EMPENNAGE: HORIZONTAL STABILIZER, ELEVATOR, SINGLE/TWIN/SWEPT FINS & RUDDERS
// ===========================================================================
const stabHalf = W * (isTwinFin ? 0.195 : isTTail ? 0.185 : 0.175);
const finBaseY = jet && isTTail ? Y + bodyRy * 0.35 : empY;
const finH = max(0.75, H - finBaseY);
const stabY = isTTail ? finBaseY + finH * 0.66 : empY + 0.10;
const stabSweep = isTTail || is('il28') ? stabHalf * 0.52 : L * 0.03;
const stabZ = tailZ + L * (isTTail ? 0.08 : 0.105);

bone('tail');
if (!isTwinFin) {
  // Single central vertical stabilizer (swept on MiG-15/La-15/Il-28, squared tall on Il-14!)
  const finSweep = isTTail ? L * 0.13 : is('il28') ? L * 0.09 : L * 0.035;
  const topChord = is('il14') ? L * 0.068 : L * 0.040;
  // Dorsal fin fillet on Il-12, Il-14, Tu-4, Pe-8, La-9, La-11
  if (is('il12', 'il14', 'tu4', 'pe8', 'la9', 'la11', 'il28')) {
    hull('dorsal_fillet', 'z', [
      [stabZ + L * 0.05, 0, finBaseY + 0.24, 0.08, 0.26, skinMain],
      [stabZ + L * 0.18, 0, finBaseY + 0.04, 0.06, 0.08, skinMain]
    ], skinMain, 8);
  }
  hull('vertical_fin', 'y', [
    [finBaseY - 0.12, stabZ + L * 0.02, 0, L * 0.095, 0.095, skinMain],
    [finBaseY + finH * 0.58, stabZ + L * 0.01 - finSweep * 0.58, 0, L * 0.065, 0.072, skinMain],
    [finBaseY + finH, stabZ - finSweep, 0, topChord, 0.048, redNose ? 9 : 1]
  ], skinMain, 10);
  if (!livery.startsWith('aeroflot')) {
    const finStar = min(0.56, finH * 0.36);
    for (const s of sides) mark('tail_star', 20, s * 0.092, finBaseY + finH * 0.48, stabZ - finSweep * 0.45 + 0.02, 0.02, finStar, finStar, [0, 0, 0], [s > 0 ? 'west' : 'east']);
  }

  const rudZ = stabZ - finSweep * 0.5 - L * 0.042;
  bone('rudder1', 0, finBaseY + 0.15, rudZ + L * 0.02);
  hull('rudder_surf', 'y', [
    [finBaseY + 0.02, stabZ - L * 0.048, 0, L * 0.038, 0.062, 1],
    [finBaseY + finH * 0.62, stabZ - finSweep * 0.62 - L * 0.042, 0, L * 0.032, 0.052, 1],
    [finBaseY + finH * 0.98, stabZ - finSweep - L * 0.034, 0, topChord * 0.62, 0.040, redNose ? 9 : 1]
  ], 1, 8);
} else {
  // Twin vertical fins & dual rudders (Pe-2, Pe-3, Tu-2, Be-6)
  for (const s of sides) {
    const fx = s * stabHalf * 0.96;
    bone('tail');
    hull('twin_fin', 'y', [
      [stabY - finH * 0.36, stabZ - stabSweep * 0.8, fx, L * 0.074, 0.072, skinMain],
      [stabY + finH * 0.15, stabZ - stabSweep * 0.85, fx, L * 0.092, 0.082, skinMain],
      [stabY + finH * 0.62, stabZ - stabSweep * 0.95, fx, L * 0.058, 0.055, 1]
    ], skinMain, 10);
    if (!livery.startsWith('aeroflot')) {
      const finStar = min(0.48, finH * 0.34);
      for (const q of sides) mark('twin_fin_star', 20, fx + q * 0.096, stabY + finH * 0.16, stabZ - stabSweep * 0.86, 0.02, finStar, finStar, [0, 0, 0], [q > 0 ? 'west' : 'east']);
    }
    const rName = s > 0 ? 'rudder2' : 'rudder0';
    bone(rName, fx, stabY, stabZ - stabSweep - L * 0.035);
    hull('twin_rudder', 'y', [
      [stabY - finH * 0.32, stabZ - stabSweep - L * 0.045, fx, L * 0.032, 0.052, 1],
      [stabY + finH * 0.58, stabZ - stabSweep - L * 0.048, fx, L * 0.026, 0.042, 1]
    ], 1, 8);
  }
}

// Horizontal stabilizer & hinged elevator
bone('tail');
hull('horiz_stab', 'x', [-1.0, -0.82, -0.15, 0.0, 0.15, 0.82, 1.0].map(u => [
  stabHalf * u,
  -(stabZ - abs(u) * stabSweep),
  stabY + (isTwinFin ? abs(u) * 0.18 : 0),
  L * (0.078 - abs(u) * 0.034),
  B * 0.068,
  skinMain
]), skinMain, 10);

const elevHingeZ = stabZ - stabSweep * 0.55 - L * 0.048;
bone('elevator', 0, stabY, elevHingeZ);
hull('elevator_surf', 'x', [-0.96, -0.48, 0.0, 0.48, 0.96].map(u => [
  stabHalf * u,
  -(stabZ - abs(u) * stabSweep - L * 0.058),
  stabY + (isTwinFin ? abs(u) * 0.18 : 0),
  L * 0.024,
  B * 0.042,
  1
]), 1, 8);

// ===========================================================================
// 5. ENGINES, COWLINGS, EXPOSED RADIAL CYLINDERS, EXHAUSTS, NACELLES & PROPS
// ===========================================================================
const motorPositions = [];
if (E === 1) {
  if (is('mbr2')) motorPositions.push([0, wingRootY + 1.08, rootZ + 0.65]);
  else if (is('be4')) motorPositions.push([0, wingRootY + 0.58, rootZ + 1.05]);
  else motorPositions.push([0, Y - (S.audio_kind.includes('inline') && !jet && !is('p39') ? 0.05 : 0), N - 0.30]);
} else if (E === 2 && !is('mig9')) {
  const mx = W * (jet ? 0.195 : seaplane ? 0.145 : 0.168);
  for (const s of sides) {
    const mu = mx / (W * 0.5);
    const my = yAt(mu) + (jet ? -0.48 : is('pby5', 'be6') ? 0.08 : is('il12', 'il14') ? 0.16 : -0.10);
    const mz = zAt(mu) + chordAt(mu) * 0.52 + (jet ? 0.85 : R * 0.28);
    motorPositions.push([s * mx, my, mz]);
  }
} else if (E === 4) {
  for (const frac of [0.135, 0.275]) {
    for (const s of sides) {
      const mx = s * W * frac, mu = frac * 2;
      const my = yAt(mu) - 0.08;
      const mz = zAt(mu) + chordAt(mu) * 0.52 + R * 0.26;
      motorPositions.push([mx, my, mz]);
    }
  }
}

for (let mIdx = 0; mIdx < motorPositions.length; mIdx++) {
  const [mx, my, mz] = motorPositions[mIdx];
  const offCenter = abs(mx) > 0.05 || seaplane;
  bone('engine' + mIdx);

  if (jet) {
    // Twin underwing turbojet pods (Su-9 1946, Il-28)
    const podR = R * 0.46, podL = is('il28') ? 4.45 : 3.45;
    hull('jet_nacelle', 'z', [
      [mz - podL, mx, my, podR * 0.64, podR * 0.64, 14],
      [mz - podL * 0.72, mx, my, podR * 0.96, podR * 0.98, skinMain],
      [mz - podL * 0.25, mx, my, podR, podR * 1.02, 17],
      [mz, mx, my, podR * 0.84, podR * 0.84, 7]
    ], skinMain, 16);
    drum('pod_intake', 6, mx, my, mz + 0.02, podR * 0.72, 0.06);
    drum('pod_cone', 7, mx, my, mz + 0.06, podR * 0.26, 0.16, 'z', 0.03);
    drum('pod_nozzle', 6, mx, my, mz - podL - 0.02, podR * 0.56, 0.08);
    const mu = abs(mx) / (W * 0.5);
    box('pod_pylon', skinMain, mx, (my + yAt(mu)) * 0.5, zAt(mu), podR * 0.62, abs(yAt(mu) - my), chordAt(mu) * 0.72);
    exhausts.push([mx, my, mz - podL - 0.08]);
    continue;
  }

  // Piston Nacelle / Cowling
  const cowlR = offCenter ? min(0.84, R * 0.195) : B * 0.46;
  if (offCenter) {
    const nacL = max(1.8, R * 0.92);
    hull('engine_nacelle', 'z', [
      [mz - nacL, mx, my, 0.14, 0.16, skinMain],
      [mz - nacL * 0.55, mx, my, cowlR * 0.88, cowlR * 0.92, skinMain],
      [mz - 0.22, mx, my, cowlR, cowlR, 17],
      [mz - 0.04, mx, my, cowlR * 0.92, cowlR * 0.92, 2]
    ], skinMain, 16);
    if (is('mbr2', 'be4')) {
      for (const s of sides) {
        link('engine_mount_f', 2, [s * 0.34, wingRootY, rootZ + 0.35], [s * 0.22, my - 0.15, mz - 0.35], 0.075);
        link('engine_mount_r', 2, [s * 0.34, wingRootY, rootZ - 0.35], [s * 0.22, my - 0.15, mz - 1.15], 0.075);
      }
    }
  }

  // Engine-family specific detailing
  const isM11Exposed = is('po2', 'ut1', 'ut2');
  const isRadial = S.audio_kind.includes('radial');
  if (isM11Exposed) {
    drum('m11_crankcase', 5, mx, my, mz - 0.18, 0.24, 0.34);
    for (let c = 0; c < 5; c++) {
      const ca = -pi / 2 + (c * 2 * pi) / 5 + pi; // top cylinder upright
      const cx = mx + 0.36 * cos(ca), cy = my - 0.36 * sin(ca);
      link('m11_cyl', 5, [mx, my, mz - 0.18], [cx, cy, mz - 0.18], 0.14);
      link('m11_head', 7, [cx * 0.85 + mx * 0.15, cy * 0.85 + my * 0.15, mz - 0.18], [mx + 0.49 * cos(ca), my - 0.49 * sin(ca), mz - 0.18], 0.16);
    }
    exhausts.push([mx, my - 0.28, mz - 0.35]);
  } else if (isRadial) {
    drum('cowl_ring', is('i15') ? 7 : 2, mx, my, mz - 0.22, cowlR * 1.01, 0.36, 'z', cowlR * 0.94);
    drum('cowl_shutter', 22, mx, my, mz - 0.06, cowlR * 0.84, 0.04);
    // Yak-18 5-blister cowling
    if (is('yak18')) {
      for (let b = 0; b < 5; b++) {
        const ba = pi / 2 + (b * 2 * pi) / 5;
        box('valve_blister', skinMain, mx + cowlR * 0.98 * cos(ba), my + cowlR * 0.98 * sin(ba), mz - 0.28, 0.14, 0.14, 0.42, [0, 0, ba * deg - 90]);
      }
    }
    // La-5FN iconic full-length dorsal cowling air scoop!
    if (is('la5fn')) {
      box('la5fn_scoop', skinMain, mx, my + cowlR + 0.06, mz - 0.72, 0.22, 0.16, 1.35);
      box('scoop_mouth', 6, mx, my + cowlR + 0.07, mz - 0.05, 0.16, 0.10, 0.04);
    }
    // La-11 chin oil-cooler scoop
    if (is('la11', 'an2')) {
      box('chin_cooler', skinMain, mx, my - cowlR - 0.06, mz - 0.46, 0.32, 0.18, 0.65);
      box('cooler_grille', 22, mx, my - cowlR - 0.06, mz - 0.13, 0.26, 0.12, 0.04);
    }
    // Cooling gills & exhaust collector stubs
    for (let gIdx = 0; gIdx < 8; gIdx++) {
      const ga = (gIdx * pi) / 4;
      box('cowl_gill', 4, mx + cowlR * 0.96 * cos(ga), my + cowlR * 0.96 * sin(ga), mz - 0.48, 0.09, 0.09, 0.12);
    }
    exhausts.push([mx + (mx >= 0 ? 0.25 : -0.25), my - cowlR * 0.6, mz - 0.55]);
  } else {
    // Inline V12 (Yak, MiG-1/3, LaGG-3, Il-2/10, Pe-2/3, SB, TB-3, Pe-8, R-5, MBR-2, P-39)
    const stackZ = is('p39') ? P - 0.65 : mz - 0.65;
    const stackY = is('p39') ? Y + 0.18 : my + 0.06;
    for (const s of sides) {
      for (let st = 0; st < 6; st++) {
        box('exhaust_stub', 14, mx + s * (offCenter ? cowlR * 0.88 : B * 0.44), stackY, stackZ - st * 0.12, 0.14, 0.085, 0.085, [0, s * 18, 0]);
      }
    }
    exhausts.push([mx, stackY, stackZ - 0.55]);
    if (is('tb3', 'sb', 'r5')) {
      box('frontal_radiator', 22, mx, my - 0.14, mz - 0.10, cowlR * 1.15, cowlR * 1.25, 0.14);
    }
  }

  // Animated Propeller ('prop0' .. 'prop3') centered on EXACT shaft pivot [mx, my, mz]
  const propZ = mz + 0.04;
  bone('prop' + mIdx, mx, my, propZ);
  drum('prop_spinner', redNose ? 9 : 7, mx, my, propZ + 0.14, R * 0.082, 0.46, 'z', 0.032, 14);
  drum('prop_collar', 5, mx, my, propZ - 0.03, R * 0.072, 0.12, 'z', R * 0.072, 12);
  for (let b = 0; b < D; b++) {
    const ba = (b * 2 * pi) / D;
    const pt = frac => [mx + R * frac * sin(ba), my + R * frac * cos(ba), propZ];
    link('prop_blade', 4, pt(0.05), pt(0.45), R * 0.052, 0.042);
    link('blade_tip', 9, pt(0.44), pt(0.50), R * 0.048, 0.038);
  }
}

// Fuselage Radiators, dorsal scoops & gun barrels
bone('body');
if (is('yak1', 'yak7', 'yak9', 'lagg3', 'mig1', 'mig3', 'il2', 'il2m', 'il10', 'la9')) {
  const radZ = is('mig1', 'mig3') ? P - 0.15 : P - 0.55;
  box('belly_radiator_bath', 3, 0, Y - bodyRy - 0.08, radZ, B * 0.56, 0.24, 1.15);
  box('belly_rad_grille', 22, 0, Y - bodyRy - 0.08, radZ + 0.56, B * 0.48, 0.18, 0.04);
}
if (is('yak1', 'yak7', 'yak9', 'lagg3')) {
  box('chin_oil_cooler', 3, 0, Y - bodyRy * 0.78, N - 0.95, B * 0.36, 0.18, 0.72);
}
if (is('p39')) {
  box('dorsal_carb_scoop', skinMain, 0, canopyTop - 0.16, P - 0.62, 0.24, 0.24, 0.55);
}
if (is('il2', 'il2m', 'il10')) {
  box('cowl_top_scoop', skinMain, 0, min(Y + bodyRy * 0.72, floorY + 0.84), N - 1.35, 0.28, 0.18, 0.58);
}
if (!isOpenCockpit && !jet && !is('tb3')) {
  const mastZ = isTransport ? P + 0.2 : cabEnd - 0.22;
  link('radio_mast', 5, [0, Y + (seaplane ? -0.1 : bodyRy * 0.72), mastZ], [0, canopyTop + 0.26, mastZ - 0.08], 0.042);
}
if (isTTail || is('il28', 'mig9', 'yak23')) {
  const pu = 0.74, pz = zAt(pu) + chordAt(pu) * 0.40;
  link('pitot_boom', 7, [W * 0.5 * pu, yAt(pu), pz], [W * 0.5 * pu, yAt(pu), pz + 0.75], 0.028);
}

// Forward Armament Barrels & Muzzle Coordinates
if (armed) {
  if (is('il2', 'il2m', 'il10')) {
    for (const s of sides) {
      const gx = s * W * 0.22, gy = yAt(0.44) - 0.04, gz = zAt(0.44) + chordAt(0.44) * 0.48;
      link('vya23_fairing', 5, [gx, gy, gz - 0.35], [gx, gy, gz + 0.58], 0.075);
      muzzles.push([round(gx * 1000) / 1000, round(gy * 1000) / 1000, round(max(N + 0.32, gz + 0.62) * 1000) / 1000]);
    }
  } else if (is('mig15', 'mig15bis', 'la15', 'yak15', 'yak17', 'yak23', 'su9_46')) {
    for (const s of sides) {
      const gx = s * B * 0.22, gy = Y - bodyRy * 0.68, gz = N - 0.42;
      link('jet_cannon_pack', 5, [gx, gy, gz - 0.65], [gx, gy, gz + 0.38], 0.068);
      muzzles.push([round(gx * 1000) / 1000, round(gy * 1000) / 1000, round((N + 0.35) * 1000) / 1000]);
    }
  } else if (is('i16', 'i15', 'i15bis', 'i153')) {
    for (const s of sides) {
      const wingGun = is('i16'), gx = s * (wingGun ? W * 0.16 : B * 0.40), gy = wingGun ? Y - 0.22 : Y + bodyRy * 0.30, gz = wingGun ? rootZ + C * 0.48 : N - 0.62;
      link('wing_shkas', 5, [gx, gy, gz - 0.22], [gx, gy, gz + 0.30], 0.046);
      muzzles.push([round(gx * 1000) / 1000, round(gy * 1000) / 1000, round((N + 0.35) * 1000) / 1000]);
    }
  } else {
    // Hub / Cowl synchronized cannons
    if (jet || E !== 1 || seaplane) link('nose_gun', 5, [0, Y - bodyRy * 0.10, N - 0.55], [0, Y - bodyRy * 0.12, N + 0.06], 0.07);
    else for (const s of sides) box('cowl_gun_trough', 5, s * B * 0.18, Y + bodyRy * 0.56, N - 0.95, 0.065, 0.20, 0.62);
    muzzles.push([0, round(Y * 1000) / 1000, round((N + 0.38) * 1000) / 1000]);
  }
}

// ===========================================================================
// 6. LANDING GEAR (EXACT GROUND-PLANE SOLVE: ZERO FLOATING WHEELS!)
// ===========================================================================
const pureFlyingBoat = seaplane && !amphibian;
if (!pureFlyingBoat) {
  const isTricycle = pitch === 0;
  const mainZ = isTricycle ? -0.38 : 0.18;
  const tireR = min(0.68, max(0.24, W * (isHeavy ? 0.017 : 0.029)));
  const tireY = groundY(tireR, mainZ);
  const trackX = is('la15') ? B * 0.72 : (E >= 2 && !is('mig9', 'pby5')) ? abs(motorPositions[0][0]) : W * (isBiplane ? 0.105 : 0.138);

  for (const s of sides) {
    const sideTag = s > 0 ? 'L' : 'R';
    const attachX = is('la15', 'pby5') ? s * B * 0.42 : s * (E >= 2 && !is('mig9') ? trackX : trackX * 0.76);
    const attachY = is('la15', 'pby5') ? Y - bodyRy * 0.35 : (isBiplane ? Y - bodyRy * 0.50 : yAt(min(0.95, abs(attachX) / (W * 0.5))));
    const wheelX = s * trackX;

    // Underwing wheel-well pods on Il-2 / Il-2M!
    if (is('il2', 'il2m')) {
      bone('body');
      hull('il2_gear_pod', 'z', [
        [mainZ - 0.95, wheelX, attachY - 0.10, 0.14, 0.14, skinMain],
        [mainZ - 0.15, wheelX, attachY - 0.12, 0.28, 0.24, skinMain],
        [mainZ + 0.55, wheelX, attachY - 0.08, 0.18, 0.16, skinMain]
      ], skinMain, 10);
    }

    bone('gear' + sideTag, attachX, attachY, mainZ);
    const bogieOffsets = is('tb3') ? [-0.52, 0.52] : [0];
    for (const bz of bogieOffsets) {
      const wz = mainZ + bz, wy = groundY(tireR, wz);
      link('gear_strut', 5, [wheelX, wy, wz], [attachX, attachY, mainZ], 0.115);
      link('oleo_piston', 7, [wheelX, wy, wz], [(wheelX + attachX) * 0.5, (wy + attachY) * 0.5, (wz + mainZ) * 0.5], 0.14);
      link('drag_brace', 2, [wheelX, wy + tireR * 0.35, wz], [isBiplane || is('ut1', 'ut2', 'an2') ? s * B * 0.34 : attachX, attachY, mainZ - 0.58], 0.068);
      if (!fixed) {
        link('gear_door', 3, [wheelX + s * 0.12, wy + 0.10, wz], [attachX + s * 0.10, attachY, mainZ], 0.048, tireR * 1.15);
      } else if (is('i15', 'ut1', 'ut2')) {
        hull('wheel_spat', 'z', [
          [wz - tireR * 1.35, wheelX, wy + tireR * 0.25, 0.08, tireR * 0.55, skinMain],
          [wz, wheelX, wy + tireR * 0.15, 0.20, tireR * 0.92, skinMain],
          [wz + tireR * 1.15, wheelX, wy + tireR * 0.10, 0.12, tireR * 0.65, skinMain]
        ], skinMain, 10);
      }

      if (fixed) bone('wheel' + sideTag, wheelX, wy, wz);
      const twinWheels = is('tu4', 'il12', 'il14', 'il28');
      for (const wxOff of twinWheels ? [-tireR * 0.38, tireR * 0.38] : [0]) {
        drum('main_tire', 4, wheelX + wxOff, wy, wz, tireR, tireR * (twinWheels ? 0.44 : 0.58), 'x', tireR, 18);
        drum('main_rim', 7, wheelX + wxOff, wy, wz, tireR * 0.58, tireR * (twinWheels ? 0.48 : 0.62), 'x', tireR * 0.58, 14);
        drum('main_hub', 5, wheelX + wxOff, wy, wz, tireR * 0.26, tireR * (twinWheels ? 0.53 : 0.68), 'x', tireR * 0.26, 10);
      }
      if (fixed) bone('gear' + sideTag);
    }
    if (is('tb3')) {
      link('bogie_beam', 5, [wheelX, groundY(tireR, mainZ - 0.52), mainZ - 0.52], [wheelX, groundY(tireR, mainZ + 0.52), mainZ + 0.52], 0.11);
    }
  }

  // Auxiliary Wheel: Nosewheel (tricycle) OR Tailwheel (taildragger) — exact groundY!
  const auxZ = isTricycle ? min(N - 0.75, max(1.85, N * 0.62)) : tailZ + L * 0.12;
  const auxR = isTricycle ? max(0.20, tireR * 0.66) : max(0.13, tireR * 0.42);
  const auxY = groundY(auxR, auxZ);
  const auxAttachY = isTricycle ? Y - bodyRy * 0.45 : empY - 0.04;

  bone('gearC', 0, auxAttachY, auxZ);
  link('aux_fork', 5, [0, auxAttachY + 0.08, auxZ], [0, auxY, auxZ], 0.098);
  link('aux_oleo', 7, [0, (auxAttachY + auxY) * 0.5, auxZ], [0, auxY, auxZ], 0.115);
  if (!fixed && isTricycle) {
    box('nose_gear_door', 3, 0.14, (auxAttachY + auxY) * 0.55, auxZ, 0.038, abs(auxAttachY - auxY) * 0.75, auxR * 1.6);
  }
  drum('aux_tire', 4, 0, auxY, auxZ, auxR, auxR * 0.64, 'x', auxR, 14);
  drum('aux_rim', 7, 0, auxY, auxZ, auxR * 0.55, auxR * 0.70, 'x', auxR * 0.55, 10);
}

// Sub-millimetre de-coplanarization pass across all cubes so zero coplanar faces exist!
for (const [j, c] of Cube.all.entries()) {
  const eps = 0.00011 * (1 + (j % 41));
  for (let k = 0; k < 3; k++) {
    c.from[k] -= eps;
    c.to[k] += eps;
  }
}

Canvas.updateAll();
return JSON.stringify({
  id,
  elements: Outliner.elements.length,
  cubes: Cube.all.length,
  meshes: Mesh.all.length,
  groups: Group.all.length,
  seats,
  muzzles,
  exhausts
});
