// Unit tests for sim/app/physics.js. Run: node --test sim/tests/
// Reference values: Anderson, Modern Compressible Flow 3rd ed., App. A and B tables [T1],
// NACA 1135 [T4]; regime boundaries from the hand calculation in sim/plan.md section 5.
const test = require("node:test"), assert = require("node:assert");
const path = require("path"), fs = require("fs");
const N = require("../app/physics.js");
const GEO = require("../app/geometry.js");
const design = JSON.parse(fs.readFileSync(path.join(__dirname, "../../design/design_calc_out.json"), "utf8"));

const sig = (a, b, s = 4) => {           // equal to s significant figures
  const r = Number(a.toPrecision(s)), e = Number(b.toPrecision(s));
  assert.strictEqual(r, e, `${a} vs ${b} at ${s} s.f.`);
};

test("isentropic table, 4 s.f. [T1 App. A]", () => {
  const rows = [[0.5, 1.186, 1.050, 1.340], [1.5, 3.671, 1.450, 1.176], [2.0, 7.824, 1.800, 1.688], [3.0, 36.73, 2.800, 4.235]];
  for (const [M, p, T, A] of rows) { sig(N.p0p(M), p); sig(N.T0T(M), T); sig(N.AR(M), A); }
});

test("area-ratio and pressure-ratio inversion round-trips", () => {
  for (const M of [0.2, 0.5, 0.9, 1.2, 1.7, 2.5]) {
    assert.ok(Math.abs(N.M_of_AR(N.AR(M), M > 1) - M) < 1e-9);
    assert.ok(Math.abs(N.M_of_p0p(N.p0p(M)) - M) < 1e-9);
  }
});

test("normal shock table, 4 s.f. [T1 App. B]", () => {
  const rows = [[1.5, 2.458, 0.7011, 0.9298], [2.0, 4.500, 0.5774, 0.7209], [3.0, 10.33, 0.4752, 0.3283]];
  for (const [M, pr, M2, p0r] of rows) { sig(N.ns_p(M), pr); sig(N.ns_M2(M), M2); sig(N.ns_p0(M), p0r); }
});

test("Rayleigh pitot p02/p1 at M = 2 is 5.640 [T4]", () => sig(N.pitot(2.0), 5.640));

test("Prandtl-Meyer nu(2) = 26.38 deg [T1 App. C]", () => sig(N.nu(2) * 180 / Math.PI, 26.38));

test("regime boundaries match the hand calculation within 0.1 psig", () => {
  // eps = 1.3373, pa = 14.696 psia: r1 -> 2.75, r2 -> 7.94, r3 -> 57.84 psig (plan.md 5)
  const b = N.boundaryPressures(GEO.S.A_ratio_cad, 14.696);
  assert.ok(Math.abs(b.first_critical - 2.75) < 0.1, b.first_critical);
  assert.ok(Math.abs(b.shock_at_exit - 7.94) < 0.1, b.shock_at_exit);
  assert.ok(Math.abs(b.design - 57.84) < 0.1, b.design);
});

const base = { T0: 293.15, pa_psia: 14.696, material: "acrylic", torque_inlb: 60, humidity: "dryer PDP -40 C" };

test("regime switches at each boundary for every design", () => {
  for (const T of ["S", "M", "L"]) {
    const G = GEO[T], b = N.boundaryPressures(G.A_ratio_cad, 14.696);
    const reg = p => N.solve(G, { ...base, p0_psig: p }).regime;
    assert.strictEqual(reg(0), "no flow");
    assert.strictEqual(reg(b.first_critical - 0.1), "subsonic");
    assert.strictEqual(reg(b.first_critical + 0.1), "shock in nozzle");
    assert.strictEqual(reg(b.shock_at_exit + 0.1), "over-expanded");
    assert.strictEqual(reg(b.design), "design");
    assert.strictEqual(reg(b.design * 1.2), "under-expanded");
  }
});

test("shock moves downstream monotonically as p0 rises", () => {
  for (const T of ["S", "M", "L"]) {
    const G = GEO[T], b = N.boundaryPressures(G.A_ratio_cad, 14.696);
    let last = -Infinity;
    for (let k = 1; k < 20; k++) {
      const p = b.first_critical + (b.shock_at_exit - b.first_critical) * k / 20;
      const R = N.solve(G, { ...base, p0_psig: p });
      assert.ok(R.shock.x >= last - 1e-12, `${T} at ${p}`); last = R.shock.x;
    }
  }
});

test("design point: exit Mach 1.7 and pe = pa", () => {
  for (const T of ["S", "M", "L"]) {
    const G = GEO[T], b = N.boundaryPressures(G.A_ratio_cad, 14.696);
    const R = N.solve(G, { ...base, p0_psig: b.design });
    assert.ok(Math.abs(R.perf.Me - 1.7) < 0.005, R.perf.Me);
    assert.ok(Math.abs(R.perf.pe / N.PSI - 14.696) < 0.01);
  }
});

test("mass flow and thrust match design_calc within 0.5 %", () => {
  let checked = 0;
  for (const T of ["S", "M", "L"]) {
    const d = design[T]; if (!d || !d.flow) continue;
    for (const op of Object.values(d.flow)) {
      const R = N.solve(GEO[T], { ...base, p0_psig: op.p0_psig });
      if (op.mdot_gps) { assert.ok(Math.abs(R.perf.mdot_gps / op.mdot_gps - 1) < 0.005, `${T} mdot ${op.p0_psig}`); checked++; }
      if (op.thrust_N) { assert.ok(Math.abs(R.perf.thrust / op.thrust_N - 1) < 0.005, `${T} thrust ${op.p0_psig}`); checked++; }
    }
  }
  assert.ok(checked > 0, "no design_calc operating points found");
});

test("each failure mode flips at its computed failure pressure (+/- 0.5 psig)", () => {
  const thin = { ...base, t_in: 0.0625 };
  let flipped = 0;
  for (const T of ["S", "M", "L"]) {
    for (const inp of [base, thin]) {
      const G = GEO[T];
      for (const [key] of N.MODES) {
        const pf = N.failurePressure(G, inp, {}, key);
        if (pf === null || pf === 0) continue;
        const SF = p => N.MODES.find(m => m[0] === key)[2](N.structuralAt(G, inp, {}, p));
        assert.ok(SF(pf - 0.5) >= 1, `${T} ${key} below ${pf}`);
        assert.ok(SF(pf + 0.5) < 1, `${T} ${key} above ${pf}`);
        const R = N.solve(G, { ...inp, p0_psig: pf + 0.5 });
        assert.ok(R.struct.modes.find(m => m.key === key).failed);
        flipped++;
      }
    }
  }
  assert.ok(flipped >= 6, `only ${flipped} modes reached failure`);
});

test("thin cover fails inside the 0-150 psig slider range", () => {
  const R = N.solve(GEO.S, { ...base, t_in: 0.0625, p0_psig: 150 });
  assert.ok(R.struct.modes.find(m => m.key === "cover").failed);
});

test("friction is labeled as an estimate and stays small", () => {
  const R = N.solve(GEO.S, { ...base, p0_psig: 57.84 });
  assert.strictEqual(R.perf.friction.label, "ESTIMATE");
  assert.ok(R.perf.friction.thrust_frac > 0 && R.perf.friction.thrust_frac < 0.1);
});

test("thrustN reproduces design_calc thrust (S/M/L at design and 100 psig) and F = mdot*Ve + (pe-pa)*Ae", () => {
  const inp = { T0: 293.15, pa_psia: 14.696, humidity: "dryer PDP -40 C", material: "acrylic", torque_inlb: 60 };
  const want = { S: [13.1, 22.6], M: [21.9, 37.8], L: [34.5, 59.6] };
  for (const T of ["S", "M", "L"]) {
    const G = GEO[T], i = Object.assign({ t_in: G.window_t_mm / 25.4 }, inp);
    const des = design[T].flow.design;
    for (const [k, p0, w] of [["design", des.p0_psig, want[T][0]], ["100 psig", 100, want[T][1]]]) {
      const F = N.thrustN(G, p0, i);
      assert.ok(Math.abs(F - w) < 0.1, `${T} ${k}: ${F}`);
      assert.ok(Math.abs(F / design[T].flow[k].thrust_N - 1) < 0.005);
      const R = N.solve(G, Object.assign({ p0_psig: p0 }, i), {});
      assert.ok(Math.abs(F - (R.perf.mdot * R.perf.Ve + (R.perf.pe - R.inputs.pa) * R.Ae)) < 1e-9);
    }
  }
  // shock in the nozzle: pe = pa, so no pressure term
  const R = N.solve(GEO.M, { p0_psig: 5, T0: 293.15, pa_psia: 14.696, humidity: "dryer PDP -40 C", material: "acrylic", t_in: 0.125, torque_inlb: 60 }, {});
  assert.strictEqual(R.regime, "shock in nozzle"); assert.strictEqual(R.perf.thrust_pressure, 0);
});
