// Motion of a dial over a chosen interval.
//
// Up to one day every arbor turns at its true rate. Over a longer interval the point is
// one slow indication, so everything that would only spin is held still and faded, and
// the pointer that shows the indication is coloured, with an arc for the way it has gone.
//
// interval: { span      days shown in one run
//             pointer   name of the mesh that shows the indication
//             scale     arbor that carries the scale it is read on; none for the fixed dial
//             daily     arbor whose rotation is taken away, as if the dial were seen once
//                       a day at the same hour; the arbors in `coaxial` turn relative to it
//             arc       [inner radius, outer radius, height above the dial] in metres
//             beam      [from, to] radii of the line laid along the pointer
//             text      caption: what the interval demonstrates }
const ACCENT = 0xff2f92;
const TURN = 2 * Math.PI;

export function intervals(T, model, axes, coaxial, list) {
  const arbor = new Map(axes.map(o => [o.name, o]));
  const rate = name => arbor.get(name).userData.turns_per_day;
  const pairRate = (name, reference) => rate(name) -
    (reference && coaxial.includes(name) ? rate(reference) : 0);
  const meshes = [];
  model.traverse(o => { if (o.isMesh) meshes.push(o); });
  const carrier = o => {
    while (o && o.userData.turns_per_day === undefined) o = o.parent;
    return o;
  };

  const flat = opacity => new T.MeshBasicMaterial(
    { color: ACCENT, transparent: true, opacity, depthTest: false, side: T.DoubleSide });
  const marks = new T.Group(), beam = new T.Mesh(new T.BufferGeometry(), flat(.5));
  const arc = new T.Mesh(new T.BufferGeometry(), flat(.95));
  marks.add(beam, arc);
  marks.renderOrder = beam.renderOrder = arc.renderOrder = 10;
  model.parent.add(marks);

  // Direction of a pointer when its arbor stands at zero: towards its farthest point.
  const zero = new Map();
  for (const { pointer } of list) {
    if (zero.has(pointer)) continue;
    const mesh = meshes.find(o => o.name === pointer), a = carrier(mesh);
    a.quaternion.identity();
    a.updateWorldMatrix(true, true);
    const at = mesh.geometry.attributes.position, p = new T.Vector3();
    let far = 0, angle = 0;
    for (let i = 0; i < at.count; i++) {
      p.fromBufferAttribute(at, i).applyMatrix4(mesh.matrixWorld);
      const r = Math.hypot(p.x, p.y);
      if (r > far) { far = r; angle = Math.atan2(p.y, p.x); }
    }
    zero.set(pointer, { angle, arbor: a.name });
  }

  const own = new Map(meshes.map(o => [o, o.material]));
  const variants = new Map();
  function variant(o, kind) {
    const key = o.uuid + kind;
    if (variants.has(key)) return variants.get(key);
    const m = own.get(o).clone();
    if (kind === 'focus') {
      m.map = null;
      m.color.setHex(ACCENT);
      m.emissive.setHex(ACCENT);
      m.emissiveIntensity = .55;
      m.metalness = 0;
    } else if (o.name.startsWith('rucka')) {              // a hand held still
      m.transparent = true;
      m.opacity = .22;
      m.depthWrite = false;
    } else {                                              // a disc held still
      m.color.multiplyScalar(.45);
    }
    variants.set(key, m);
    return m;
  }

  let now = list[0], start = 0, held = new Set(), dial = true;
  const long = () => now.span > 1;
  const speed = name => held.has(name) ? 0 :
    rate(name) - (long() && now.daily && coaxial.includes(name) ? rate(now.daily) : 0);
  // Turns since zero: true up to the moment the interval was chosen, then as shown.
  const turns = (name, days) => (rate(name) * start) % 1 + speed(name) * (days - start);

  return {
    get current() { return now; },
    get long() { return long(); },
    /** Starts again from zero. */
    reset(days = 0) { start = days; },
    pairPeriod(gear, reference) {
      return 1 / Math.abs(pairRate(carrier(gear).name, reference));
    },
    // Keep both members of the selected mesh moving, even over long intervals.
    // Carried arbors already store their rates relative to their own carrier.
    updatePair(days, reference) {
      marks.visible = false;
      const y = new T.Vector3(0, 1, 0);
      for (const o of axes) {
        const velocity = pairRate(o.name, reference);
        o.quaternion.setFromAxisAngle(y, TURN * ((velocity * days) % 1));
      }
    },
    /** Chooses an interval at the given time; returns the time to go on from. */
    choose(index, days, onDial) {
      // The daily rotation was taken away, so go on at the same hour of the day.
      if (long() && now !== list[index]) days = start + Math.round(days - start);
      if (now !== list[index]) start = days;
      now = list[index];
      dial = onDial;
      held = new Set();
      // On the dial two turns are the limit. The views of the train allow more, so that
      // wheels meshing with the slow ones keep turning together.
      const limit = dial ? 2 : 16;
      if (long()) for (const o of axes) if (Math.abs(speed(o.name) * now.span) > limit) held.add(o.name);
      return days;
    },
    /** Colours for the meshes; call after the viewer has set its own materials. */
    paint() {
      const focus = zero.get(now.pointer);
      for (const o of meshes) {
        const a = carrier(o);
        if (!dial || !a) { if (variants.has(o.uuid + 'focus') || variants.has(o.uuid + 'held')) o.material = own.get(o); continue; }
        o.material = o.name === now.pointer ? variant(o, 'focus')
          : held.has(a.name) && focus.arbor !== a.name ? variant(o, 'held') : own.get(o);
      }
    },
    /** Turns the arbors; base is the start of the current run. */
    update(days, base, camera) {
      const y = new T.Vector3(0, 1, 0);
      for (const o of axes) o.quaternion.setFromAxisAngle(y, TURN * (turns(o.name, days) % 1));
      marks.visible = dial && camera.position.z > 0;
      if (!marks.visible) return;
      const { angle, arbor: name } = zero.get(now.pointer);
      const end = angle + TURN * turns(name, days);
      const way = speed(name) - (now.scale ? speed(now.scale) : 0);
      const [r0, r1, z] = now.arc, sweep = TURN * way * (days - base);
      arc.geometry.dispose();
      arc.geometry = new T.RingGeometry(r0, r1, 180, 1, end - sweep, sweep || 1e-6);
      arc.position.z = z;
      const [b0, b1] = now.beam, w = (r1 - r0) * .45;
      beam.geometry.dispose();
      beam.geometry = new T.PlaneGeometry(b1 - b0, w).translate((b0 + b1) / 2, 0, 0);
      beam.rotation.z = end;
      beam.position.z = z;
    }
  };
}

/** Elapsed time; over a long interval the hour of the day does not change. */
export function elapsed(days, long) {
  if (long) return '+' + Math.floor(days) + ' d';
  const s = Math.floor(days * 86400);
  return '+' + Math.floor(s / 86400) + ' d  ' +
    [s / 3600, s / 60, s].map((n, i) => String(Math.floor(n) % (i ? 60 : 24)).padStart(2, '0')).join('∶');
}
