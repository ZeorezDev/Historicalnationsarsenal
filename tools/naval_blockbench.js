// Blockbench MCP execute_script: builds one HNA naval model from build/naval/<id>.json (made by tools/naval_build.py).
// Units in params are blocks; Blockbench pixels = 16 x blocks. Local frame: +Z bow, +X port, y = 0 waterline.
const P = params
const S = 1024, C = 128, PER = S / C
const v = (x, y, z) => [16 * x, 16 * y, 16 * z]
if (!Project || Project.format !== Formats.free || !Project.hnaBatch || Project.name !== Project.hnaBatch || !Project.saved) newProject(Formats.free)
else { Outliner.elements.slice().forEach(e => e.remove()); Group.all.slice().forEach(g => g.remove()); Texture.all.slice().forEach(t => t.remove()) }
Project.name = P.id
Project.hnaBatch = P.id
Project.texture_width = Project.texture_height = S

// ------------------------------------------------------------------ texture atlas: one 128 px cell per material
const cv = document.createElement('canvas'); cv.width = cv.height = S
const ctx = cv.getContext('2d')
let seed = 9001 + P.id.length * 131
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647
const shade = (hex, f) => {
  const n = parseInt(hex.slice(1, 7), 16), a = hex.length > 7 ? hex.slice(7) : ''
  const c = [n >> 16, n >> 8 & 255, n & 255].map(x => Math.max(0, Math.min(255, Math.round(x * f))))
  return '#' + c.map(x => x.toString(16).padStart(2, '0')).join('') + a
}
const cells = {}
// Pictorial cells (names, flags and, on the Soviet fleet, windows, doors and scuttles) are mapped whole, not cropped.
const WHOLE = new Set(Object.entries(P.mats).filter(([, m]) => ['name', 'flag'].includes(m.p) || P.id.startsWith('su_') && ['window', 'porthole', 'door'].includes(m.p)).map(([k]) => k))
let next = 0
function noise(x0, y0, n, light, dark, w = 2, h = 1) {
  for (let j = 0; j < n; j++) { ctx.fillStyle = rnd() < .5 ? light : dark; ctx.fillRect(x0 + rnd() * C, y0 + rnd() * C, 1 + rnd() * w, h + rnd() * h) }
}
function paintCell(name, m) {
  const i = next++, x0 = (i % PER) * C, y0 = Math.floor(i / PER) * C
  cells[name] = [x0, y0]
  ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, C, C); ctx.clip()
  const col = m.c
  ctx.fillStyle = col; ctx.fillRect(x0, y0, C, C)
  const p = m.p || 'paint'
  if (p === 'plate' || p === 'boot') {
    noise(x0, y0, 900, shade(col, 1.12) + '55', shade(col, .82) + '55')
    ctx.fillStyle = shade(col, .7)
    for (let y = 0; y < C; y += 32) ctx.fillRect(x0, y0 + y, C, 1)
    for (let r = 0; r < 4; r++) for (let x = (r % 2) * 24; x < C; x += 48) ctx.fillRect(x0 + x, y0 + r * 32, 1, 32)
    ctx.fillStyle = shade(col, 1.25)
    for (let y = 2; y < C; y += 32) for (let x = 3; x < C; x += 6) ctx.fillRect(x0 + x, y0 + y, 1, 1)
    if (p === 'plate') for (let k = 0; k < 7; k++) {                 // faint rust weeping from rivet lines
      const x = x0 + rnd() * C, y = y0 + Math.floor(rnd() * 4) * 32 + 3
      const g = ctx.createLinearGradient(0, y, 0, y + 14 + rnd() * 16); g.addColorStop(0, '#6a3a2066'); g.addColorStop(1, '#6a3a2000')
      ctx.fillStyle = g; ctx.fillRect(x, y, 1 + rnd() * 2, 30)
    }
  } else if (p === 'deck') {                                        // caulked planking, one plank = 6 px, butt joints far apart
    for (let x = 0; x < C; x += 6) {
      ctx.fillStyle = shade(col, .9 + rnd() * .18); ctx.fillRect(x0 + x, y0, 6, C)
      for (let k = 0; k < 40; k++) { ctx.fillStyle = rnd() < .5 ? '#ffffff0c' : '#3a2a1814'; ctx.fillRect(x0 + x + 1 + rnd() * 4, y0 + rnd() * C, 1, 3 + rnd() * 10) }
      ctx.fillStyle = '#2a2118aa'; ctx.fillRect(x0 + x, y0, 1, C)
      const butt = Math.floor(rnd() * C); ctx.fillStyle = '#2a211877'; ctx.fillRect(x0 + x, y0 + butt, 6, 1)
    }
  } else if (p === 'steeldeck') {
    noise(x0, y0, 700, shade(col, 1.15) + '44', shade(col, .8) + '44')
    ctx.fillStyle = shade(col, .78)
    for (let y = 0; y < C; y += 4) for (let x = (y / 4 % 2) * 2; x < C; x += 4) ctx.fillRect(x0 + x, y0 + y, 2, 1)
  } else if (p === 'window') {
    ctx.fillStyle = shade(col, 1.0); ctx.fillRect(x0, y0, C, C)
    ctx.fillStyle = '#9fc4d4'; ctx.fillRect(x0 + 12, y0 + 12, C - 24, C - 24)
    const g = ctx.createLinearGradient(x0, y0, x0 + C, y0 + C); g.addColorStop(0, '#ffffff66'); g.addColorStop(.5, '#ffffff00'); g.addColorStop(1, '#20303a55')
    ctx.fillStyle = g; ctx.fillRect(x0 + 12, y0 + 12, C - 24, C - 24)
    ctx.fillStyle = shade(col, .6); ctx.fillRect(x0 + C / 2 - 2, y0 + 12, 4, C - 24)
  } else if (p === 'glass') {
    ctx.clearRect(x0, y0, C, C); ctx.fillStyle = '#b8dcee55'; ctx.fillRect(x0, y0, C, C)
    ctx.fillStyle = '#ffffff40'; for (let k = 0; k < 6; k++) ctx.fillRect(x0 + 10 + k * 18, y0 + 8, 4, C - 16)
  } else if (p === 'porthole') {
    ctx.fillStyle = shade(col, 1); ctx.fillRect(x0, y0, C, C); noise(x0, y0, 400, '#ffffff10', '#00000012')
    ctx.fillStyle = '#b08d3c'; ctx.beginPath(); ctx.arc(x0 + 64, y0 + 64, 44, 0, 7); ctx.fill()
    ctx.fillStyle = '#7fa8b8'; ctx.beginPath(); ctx.arc(x0 + 64, y0 + 64, 34, 0, 7); ctx.fill()
    ctx.fillStyle = '#ffffff55'; ctx.beginPath(); ctx.arc(x0 + 52, y0 + 52, 12, 0, 7); ctx.fill()
  } else if (p === 'door') {
    noise(x0, y0, 400, '#ffffff12', '#00000016')
    ctx.strokeStyle = shade(col, .6); ctx.lineWidth = 4; ctx.strokeRect(x0 + 6, y0 + 6, C - 12, C - 12)
    ctx.fillStyle = shade(col, .55); ctx.fillRect(x0 + C - 26, y0 + 60, 10, 6)
    ctx.fillStyle = '#9fc4d4'; ctx.beginPath(); ctx.arc(x0 + 64, y0 + 36, 14, 0, 7); ctx.fill()
  } else if (p === 'rope') {
    for (let y = 0; y < C; y += 6) { ctx.fillStyle = shade(col, .8 + (y / 6 % 2) * .3); ctx.fillRect(x0, y0 + y, C, 3) }
    noise(x0, y0, 300, '#ffffff12', '#00000020')
  } else if (p === 'rubber') {
    noise(x0, y0, 900, '#ffffff0c', '#00000030', 3, 2)
    ctx.fillStyle = '#00000030'; for (let y = 0; y < C; y += 16) ctx.fillRect(x0, y0 + y, C, 3)
  } else if (p === 'wood') {
    for (let y = 0; y < C; y += 2) { ctx.fillStyle = shade(col, .88 + Math.sin(y * .7 + rnd()) * .08); ctx.fillRect(x0, y0 + y, C, 2) }
  } else if (p === 'funnel') {
    noise(x0, y0, 600, '#ffffff10', '#00000018')
    ctx.fillStyle = '#16181a'; ctx.fillRect(x0, y0, C, 28)                 // soot-black top band
    if (m.band) { ctx.fillStyle = m.band; ctx.fillRect(x0, y0 + 40, C, 18) }
    const g = ctx.createLinearGradient(0, y0 + 28, 0, y0 + 60); g.addColorStop(0, '#16181aaa'); g.addColorStop(1, '#16181a00')
    ctx.fillStyle = g; ctx.fillRect(x0, y0 + 28, C, 32)
  } else if (p === 'waterline') {
    ctx.fillStyle = m.c2 || '#e8e2d0'; ctx.fillRect(x0, y0, C, C)
    noise(x0, y0, 500, '#ffffff10', '#00000020')
  } else if (p === 'camo') {                                           // Baltic / fjord diagonal splinter wedges + riveted plating
    noise(x0, y0, 750, shade(col, 1.12) + '44', shade(col, .84) + '44')
    ctx.fillStyle = m.c2 || shade(col, .58)
    ctx.beginPath(); ctx.moveTo(x0 + 14, y0 + C); ctx.lineTo(x0 + 54, y0); ctx.lineTo(x0 + 86, y0); ctx.lineTo(x0 + 42, y0 + C); ctx.closePath(); ctx.fill()
    ctx.fillStyle = m.c3 || '#e8e8e6'
    ctx.beginPath(); ctx.moveTo(x0 + 54, y0); ctx.lineTo(x0 + 68, y0); ctx.lineTo(x0 + 26, y0 + C); ctx.lineTo(x0 + 14, y0 + C); ctx.closePath(); ctx.fill()
    ctx.fillStyle = shade(col, .68)
    for (let y = 0; y < C; y += 32) ctx.fillRect(x0, y0 + y, C, 1)
    for (let r = 0; r < 4; r++) for (let x = (r % 2) * 24; x < C; x += 48) ctx.fillRect(x0 + x, y0 + r * 32, 1, 32)
  } else if (p === 'turret') {                                         // armoured gunhouse plate with panel seams & rivet rows
    noise(x0, y0, 800, shade(col, 1.14) + '4a', shade(col, .82) + '4a')
    ctx.strokeStyle = shade(col, .65); ctx.lineWidth = 2; ctx.strokeRect(x0 + 3, y0 + 3, C - 6, C - 6)
    ctx.fillStyle = shade(col, .72); ctx.fillRect(x0, y0 + 64, C, 1); ctx.fillRect(x0 + 64, y0, 1, C)
    ctx.fillStyle = shade(col, 1.22)
    for (let k = 6; k < C - 4; k += 8) { ctx.fillRect(x0 + k, y0 + 6, 1, 1); ctx.fillRect(x0 + k, y0 + C - 7, 1, 1) }
  } else if (p === 'grating') {                                        // non-slip diamond tread / catwalk grating
    noise(x0, y0, 600, shade(col, 1.12) + '40', shade(col, .78) + '40')
    ctx.fillStyle = shade(col, .62)
    for (let y = 0; y < C; y += 6) for (let x = 0; x < C; x += 6) ctx.fillRect(x0 + x, y0 + y, 4, 4)
  } else if (p === 'bulkhead') {                                       // interior steel bulkhead with dado band & stiffeners
    ctx.fillStyle = col; ctx.fillRect(x0, y0, C, C)
    ctx.fillStyle = m.c2 || shade(col, .72); ctx.fillRect(x0, y0 + 76, C, C - 76)
    ctx.fillStyle = shade(col, .55); ctx.fillRect(x0, y0 + 74, C, 2)
    for (let x = 16; x < C; x += 32) ctx.fillRect(x0 + x, y0, 2, C)
    noise(x0, y0, 450, '#ffffff0e', '#00000014')
  } else if (p === 'name') {                                            // Cyrillic ship's name, stretched to the plate's aspect
    noise(x0, y0, 500, '#ffffff0e', '#00000016')
    ctx.save(); ctx.translate(x0 + 64, y0 + 74); ctx.scale(1 / m.a, 1)
    ctx.fillStyle = m.k; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = 'bold 84px Arial'
    const w = ctx.measureText(m.t).width, room = C * m.a * .94
    if (w > room) ctx.scale(room / w, 1)
    ctx.fillText(m.t, 0, 0); ctx.restore()
  } else if (p === 'flag') {
    if (m.f === 'navy') { ctx.fillStyle = '#4aa3d8'; ctx.fillRect(x0, y0 + 104, C, 24) }
    const star = (cx, cy, r) => { ctx.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, q = k % 2 ? r * .39 : r; ctx.lineTo(cx + q * Math.cos(a), cy + q * Math.sin(a)) } ctx.closePath(); ctx.fill() }
    ctx.fillStyle = m.f === 'navy' ? '#c22a20' : '#e7b930'; star(x0 + (m.f === 'navy' ? 36 : 30), y0 + (m.f === 'navy' ? 52 : 26), m.f === 'navy' ? 28 : 10)
    ctx.strokeStyle = ctx.fillStyle; ctx.lineWidth = 6; const hx = x0 + (m.f === 'navy' ? 92 : 30), hy = y0 + 52
    ctx.beginPath(); ctx.arc(hx, hy, 18, -Math.PI * .6, Math.PI * .75); ctx.stroke()
    ctx.beginPath(); ctx.moveTo(hx - 14, hy + 20); ctx.lineTo(hx + 12, hy - 8); ctx.stroke()
  } else if (p === 'metal') {
    noise(x0, y0, 900, shade(col, 1.2) + '50', shade(col, .75) + '50')
  } else {                                                             // painted steel superstructure
    noise(x0, y0, 700, '#ffffff10', '#0000001a')
    ctx.fillStyle = shade(col, .82)
    for (let y = 0; y < C; y += 64) ctx.fillRect(x0, y0 + y, C, 1)
    const g = ctx.createLinearGradient(0, y0 + C - 30, 0, y0 + C); g.addColorStop(0, '#00000000'); g.addColorStop(1, '#00000022')
    ctx.fillStyle = g; ctx.fillRect(x0, y0 + C - 30, C, 30)
  }
  ctx.restore()
}
for (const [name, m] of Object.entries(P.mats)) paintCell(name, m)
const tex = new Texture({ name: P.id + '.png', width: S, height: S }).fromDataURL(cv.toDataURL()).add(false)

// ------------------------------------------------------------------ geometry
const groups = {}
function group(name) {
  if (!groups[name]) {
    const pv = (P.pivots && P.pivots[name]) || [0, 0, 0]
    groups[name] = new Group({ name, origin: v(...pv) }).init()
  }
  return groups[name]
}
function uvRect(mat, w, h, k) {
  const [x0, y0] = cells[mat] || cells[Object.keys(cells)[0]]
  if (WHOLE.has(mat)) return [x0 + 1, y0 + 1, x0 + C - 1, y0 + C - 1]
  const du = Math.max(1, Math.min(C - 2, w * 16)), dv = Math.max(1, Math.min(C - 2, h * 16))
  const ou = ((k * 37) % Math.max(1, C - 2 - du)), ov = ((k * 53) % Math.max(1, C - 2 - dv))
  return [x0 + 1 + ou, y0 + 1 + ov, x0 + 1 + ou + du, y0 + 1 + ov + dv]
}
let count = 0
for (const c of P.cubes) {
  const [g, name, mat, x0, y0, z0, x1, y1, z1, rx = 0, ry = 0, rz = 0, ox, oy, oz] = c
  const o = ox === undefined ? [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2] : [ox, oy, oz]
  const cube = new Cube({ name, from: v(Math.min(x0, x1), Math.min(y0, y1), Math.min(z0, z1)), to: v(Math.max(x0, x1), Math.max(y0, y1), Math.max(z0, z1)),
    origin: v(...o), rotation: [rx, ry, rz], autouv: 0, box_uv: false }).addTo(group(g)).init()
  const dx = Math.abs(x1 - x0), dy = Math.abs(y1 - y0), dz = Math.abs(z1 - z0)
  const mats = typeof mat === 'string' ? {} : mat
  for (const [fn, f] of Object.entries(cube.faces)) {
    const fm = typeof mat === 'string' ? mat : (mats[fn] || mats.all)
    const [w, h] = fn === 'north' || fn === 'south' ? [dx, dy] : fn === 'east' || fn === 'west' ? [dz, dy] : [dx, dz]
    f.uv = uvRect(fm, w, h, count + fn.length)
    if (WHOLE.has(fm) && Math.min(w, h) < .12) { const [a, b] = f.uv; f.uv = [a + 1, b + 1, a + 3, b + 3] }   // panel edges: plain border colour
    f.texture = tex.uuid
  }
  count++
}
// lofted hull: sections [[z, [[x,y]...]]] half profiles from keel (x=0) to deck edge, mirrored to port/starboard
function loft(L) {
  const mesh = new Mesh({ name: L.n, vertices: {} }).addTo(group(L.g)).init()
  const ox = L.ox || 0
  let k = 0
  const face = (keys, mat, w, h) => {
    const xyz = keys.map(key=>mesh.vertices[key])
    keys = keys.filter((_,i)=>xyz[i].some((val,j)=>Math.abs(val-xyz[(i+1)%xyz.length][j])>1e-6))
    if(keys.length<3) return
    const f = new MeshFace(mesh, { vertices: keys, texture: tex.uuid })
    const [u0, v0, u1, v1] = uvRect(mat, w, h, k++)
    const corners = [[u0, v1], [u1, v1], [u1, v0], [u0, v0]]
    keys.forEach((key, j) => f.uv[key] = corners[j % 4])
    mesh.addFaces(f)
  }
  // Blockbench reorders strongly twisted quads into bow-ties (a pinhole at the knuckle): those are emitted as two triangles
  const quad = (keys, mat, w, h) => {
    const [a, b, c, d] = keys.map(q => new THREE.Vector3(...mesh.vertices[q]))
    const n1 = b.clone().sub(a).cross(c.clone().sub(a)), n2 = c.clone().sub(a).cross(d.clone().sub(a))
    if (P.id.startsWith('su_') && n1.length() > 1e-6 && n2.length() > 1e-6 && n1.normalize().dot(n2.normalize()) < .94) { face([keys[0], keys[1], keys[2]], mat, w, h); face([keys[0], keys[2], keys[3]], mat, w, h) }
    else face(keys, mat, w, h)
  }
  const matFor = y => y < (L.boot ?? 0.05) ? L.mb : y < (L.stripe ?? 0.2) ? L.ms : L.m
  let prev = null, prevPts = null, prevZ = 0
  for (const [z, half] of L.sections) {
    const pts = [...half.slice(1).reverse().map(([x, y]) => [-x, y]), ...half]   // starboard deck edge ... keel ... port deck edge
    const ring = pts.map(([x, y]) => mesh.addVertices(v(x + ox, y, z))[0])
    if (prev) {
      for (let j = 0; j < pts.length - 1; j++) {
        const ya = (pts[j][1] + pts[j + 1][1]) / 2
        const h = Math.hypot(pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1])
        quad([prev[j], prev[j + 1], ring[j + 1], ring[j]], matFor(ya), Math.abs(z - prevZ), h)
      }
      const n = pts.length - 1
      if (L.deck) face([prev[n], prev[0], ring[0], ring[n]], L.deck, Math.abs(z - prevZ), Math.abs(pts[n][0] - pts[0][0]))
    }
    prev = ring; prevPts = pts; prevZ = z
  }
  // end caps: triangle fans about the centre of the first and last sections
  for (const end of [0, L.sections.length - 1]) {
    const [z, half] = L.sections[end]
    const pts = [...half.slice(1).reverse().map(([x, y]) => [-x, y]), ...half]
    if (Math.max(...pts.map(p => Math.abs(p[0]))) < 0.02) continue
    const ring = pts.map(([x, y]) => mesh.addVertices(v(x + ox, y, z))[0])
    const cy = pts.reduce((a, p) => a + p[1], 0) / pts.length
    const centre = mesh.addVertices(v(ox, cy, z))[0]
    for (let j = 0; j < pts.length; j++) {
      const a = ring[j], b = ring[(j + 1) % pts.length]
      const keys = end === 0 ? [centre, b, a] : [centre, a, b]
      const f = new MeshFace(mesh, { vertices: keys, texture: tex.uuid })
      const [u0, v0, u1, v1] = uvRect(L.cap || L.m, 1, 1, k++)
      f.uv[keys[0]] = [u0, v0]; f.uv[keys[1]] = [u1, v0]; f.uv[keys[2]] = [u1, v1]
      mesh.addFaces(f)
    }
  }
}
for (const L of P.lofts || []) loft(L)
// free quads / triangles: [[group, name, mat, [[x,y,z]...]]]
for (const [g, name, mat, pts] of P.polys || []) {
  const mesh = new Mesh({ name, vertices: {} }).addTo(group(g)).init()
  const keys = pts.map(p => mesh.addVertices(v(...p))[0])
  const f = new MeshFace(mesh, { vertices: keys, texture: tex.uuid })
  const w = Math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2])
  const h = Math.hypot(pts[pts.length - 1][0] - pts[0][0], pts[pts.length - 1][1] - pts[0][1], pts[pts.length - 1][2] - pts[0][2])
  const [u0, v0, u1, v1] = uvRect(mat, w, h, count++)
  const corners = [[u0, v1], [u1, v1], [u1, v0], [u0, v0]]
  keys.forEach((key, j) => f.uv[key] = corners[j])
  mesh.addFaces(f)
}
// cylinders: [group, name, mat, cx, cy, cz, r, len, axis('x'|'y'|'z'), sides, r2, capMat, rx, ry, rz]; r2 tapers the far end
function rotPt(x, y, z, rx, ry, rz) {
  let a = x, b = y, c = z
  if (rx) { const r = rx * Math.PI / 180, cs = Math.cos(r), sn = Math.sin(r); const nb = b * cs - c * sn, nc = b * sn + c * cs; b = nb; c = nc }
  if (ry) { const r = ry * Math.PI / 180, cs = Math.cos(r), sn = Math.sin(r); const na = a * cs + c * sn, nc = -a * sn + c * cs; a = na; c = nc }
  if (rz) { const r = rz * Math.PI / 180, cs = Math.cos(r), sn = Math.sin(r); const na = a * cs - b * sn, nb = a * sn + b * cs; a = na; b = nb }
  return [a, b, c]
}
for (const [g, name, mat, cx, cy, cz, r, len, axis = 'y', sides = 12, r2 = r, capMat = mat, rx = 0, ry = 0, rz = 0] of P.cyls || []) {
  const mesh = new Mesh({ name, vertices: {} }).addTo(group(g)).init()
  const at = (a, b, t) => {
    const [lx, ly, lz] = axis === 'y' ? [a, t, b] : axis === 'x' ? [t, a, b] : [a, b, t]
    const [wx, wy, wz] = rotPt(lx, ly, lz, rx, ry, rz)
    return v(cx + wx, cy + wy, cz + wz)
  }
  const lo = [], hi = []
  for (let j = 0; j < sides; j++) {
    const th = (j + .5) * 2 * Math.PI / sides
    lo.push(mesh.addVertices(at(Math.cos(th) * r, Math.sin(th) * r, -len / 2))[0])
    hi.push(mesh.addVertices(at(Math.cos(th) * r2, Math.sin(th) * r2, len / 2))[0])
  }
  const circ = 2 * Math.PI * Math.max(r, r2) / sides
  for (let j = 0; j < sides; j++) {
    const k2 = (j + 1) % sides
    const keys = axis === 'y' ? [lo[j], hi[j], hi[k2], lo[k2]] : [lo[j], lo[k2], hi[k2], hi[j]]
    const f = new MeshFace(mesh, { vertices: keys, texture: tex.uuid })
    const [u0, v0, u1, v1] = uvRect(mat, circ, len, count + j)
    const span = (u1 - u0) / sides
    const a0 = u0 + span * j, a1 = a0 + Math.max(1, span)
    const corners = [[a0, v1], [a1, v1], [a1, v0], [a0, v0]]
    keys.forEach((key, i) => f.uv[key] = corners[i])
    mesh.addFaces(f)
  }
  for (const [ring, flip] of [[lo, true], [hi, false]]) {
    const c = mesh.addVertices(at(0, 0, flip ? -len / 2 : len / 2))[0]
    for (let j = 0; j < sides; j++) {
      const keys = (flip !== (axis === 'y')) ? [c, ring[(j + 1) % sides], ring[j]] : [c, ring[j], ring[(j + 1) % sides]]
      const f = new MeshFace(mesh, { vertices: keys, texture: tex.uuid })
      const [u0, v0, u1, v1] = uvRect(capMat, 2 * r, 2 * r, count + j)
      f.uv[keys[0]] = [(u0 + u1) / 2, (v0 + v1) / 2]; f.uv[keys[1]] = [u1, v0]; f.uv[keys[2]] = [u1, v1]
      mesh.addFaces(f)
    }
  }
  count++
}
Canvas.updateAll()
return { id: P.id, cubes: Cube.all.length, meshes: Mesh.all.length, groups: Object.keys(groups) }
