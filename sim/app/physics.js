// Nozzle harness physics. Pure functions, SI units inside. Sources: see sim/plan.md section 3.
// Loaded by index.html (sets window.Nozzle) and by node tests (module.exports).
(function (root) {
  "use strict";
  const g = 1.4, R = 287.05, PSI = 6894.757, INCH = 0.0254;
  const sq = Math.sqrt;

  // ---------- 3.1 isentropic [T1 ch. 3, 5] ----------
  const T0T = M => 1 + (g - 1) / 2 * M * M;
  const p0p = M => Math.pow(T0T(M), g / (g - 1));
  const AR = M => (1 / M) * Math.pow((2 / (g + 1)) * T0T(M), (g + 1) / (2 * (g - 1)));
  function bisect(f, a, b, tol = 1e-13, n = 200) {
    let fa = f(a);
    for (let i = 0; i < n; i++) {
      const m = 0.5 * (a + b), fm = f(m);
      if ((fm > 0) === (fa > 0)) { a = m; fa = fm; } else b = m;
      if (b - a < tol) break;
    }
    return 0.5 * (a + b);
  }
  function M_of_AR(a, sup) {
    if (a <= 1) return 1;
    return sup ? bisect(M => AR(M) - a, 1, 50) : bisect(M => AR(M) - a, 1e-9, 1);
  }
  const M_of_p0p = r => r <= 1 ? 0 : sq(2 / (g - 1) * (Math.pow(r, (g - 1) / g) - 1));

  // ---------- 3.2 normal shock [T1 ch. 3] ----------
  const ns_p = M => 1 + 2 * g / (g + 1) * (M * M - 1);
  const ns_M2 = M => sq((1 + (g - 1) / 2 * M * M) / (g * M * M - (g - 1) / 2));
  const ns_T = M => ns_p(M) * (2 + (g - 1) * M * M) / ((g + 1) * M * M);
  const ns_p0 = M => Math.pow((g + 1) * M * M / ((g - 1) * M * M + 2), g / (g - 1)) *
    Math.pow((g + 1) / (2 * g * M * M - (g - 1)), 1 / (g - 1));
  // Rayleigh pitot p02/p1 [T1 ch. 3]
  const pitot = M => Math.pow((g + 1) ** 2 * M * M / (4 * g * M * M - 2 * (g - 1)), g / (g - 1)) * (1 - g + 2 * g * M * M) / (g + 1);
  // Prandtl-Meyer, oblique [T1 ch. 4]
  const nu = M => M <= 1 ? 0 : sq((g + 1) / (g - 1)) * Math.atan(sq((g - 1) / (g + 1) * (M * M - 1))) - Math.atan(sq(M * M - 1));
  function oblique_from_pratio(M1, pr) {
    const Mn1 = sq((pr - 1) * (g + 1) / (2 * g) + 1);
    const beta = Math.asin(Math.min(1, Mn1 / M1));
    const th = Math.atan(2 / Math.tan(beta) * (M1 * M1 * Math.sin(beta) ** 2 - 1) / (M1 * M1 * (g + Math.cos(2 * beta)) + 2));
    return { Mn1, beta, theta: th };
  }

  // ---------- condensation [MK05, P8] ----------
  const p_ice = T => Math.exp(9.550426 - 5723.265 / T + 3.53068 * Math.log(T) - 0.00728332 * T);
  const p_liq = T => Math.exp(54.842763 - 6763.22 / T - 4.21 * Math.log(T) + 0.000367 * T +
    Math.tanh(0.0415 * (T - 218.8)) * (53.878 - 1331.22 / T - 9.44523 * Math.log(T) + 0.014025 * T));
  const HUMIDITY = { "saturated at 20 C": () => p_liq(293.15), "dryer PDP -40 C": () => p_ice(233.15), "dryer PDP -70 C": () => p_ice(203.15) };

  // ---------- materials and constants (plan 3.8) ----------
  const MATERIALS = {
    acrylic: { name: "Cast acrylic (PMMA)", S: 69.0, E: 2758, cap: 10.3, src: "R4" },
    polycarbonate: { name: "Polycarbonate (Lexan 9034)", S: 62.1, E: 2379, cap: null, src: "R2" }
  };
  const ROARK = { beta_ss: 0.75, alpha_ss: 0.1421, beta_cl: 0.5, alpha_cl: 0.0284 }; // [T4] Table 11.4, a/b -> inf
  const BOLT = { d: 0.25 * INCH, At: 0.0318 * INCH * INCH, proof: 85e3 * PSI, E: 200e9, K: 0.2, C: 0.25 };
  const AL = { Sy: 240e6 };            // 6061-T6 minimum yield [R5]
  const ORING_GAP_ALLOW = 0.254e-3;    // m (0.010 in), approximate read of the Parker extrusion chart for 70 Shore A below 1000 psi [T7], to confirm
  const RHO_STD = 101325 / (R * 293.15);

  // ---------- geometry helpers ----------
  function geom(G) {
    const d = G.depth_mm * 1e-3;
    const x = G.x_mm.map(v => v * 1e-3), A = G.y_mm.map(v => 2 * v * 1e-3 * d);
    let it = 0; for (let i = 1; i < A.length; i++) if (A[i] < A[it]) it = i;
    return { x, A, d, At: A[it], Ae: A[A.length - 1], it, w: G.y_mm.map(v => 2 * v * 1e-3) };
  }
  const interp = (xs, ys, x) => {
    if (x <= xs[0]) return ys[0];
    for (let i = 1; i < xs.length; i++) if (x <= xs[i]) { const f = (x - xs[i - 1]) / (xs[i] - xs[i - 1] || 1); return ys[i - 1] + f * (ys[i] - ys[i - 1]); }
    return ys[ys.length - 1];
  };

  // ---------- 3.3 regime boundaries ----------
  function boundaries(eps) {
    const Msub = M_of_AR(eps, false), Msup = M_of_AR(eps, true);
    const r1 = 1 / p0p(Msub), r3 = 1 / p0p(Msup), r2 = r3 * ns_p(Msup);
    return { Msub, Msup, r1, r2, r3 };
  }
  // p0 (psig) of each boundary for a given ambient
  function boundaryPressures(eps, pa_psia) {
    const b = boundaries(eps);
    return { first_critical: pa_psia / b.r1 - pa_psia, shock_at_exit: pa_psia / b.r2 - pa_psia, design: pa_psia / b.r3 - pa_psia, ...b };
  }

  // ---------- full solve ----------
  function solve(G, inp, cal) {
    cal = cal || {};
    const T0 = inp.T0 || 293.15, pa = (inp.pa_psia || 14.696) * PSI;
    const p0g = Math.max(0, inp.p0_psig), p0 = p0g * PSI + pa;
    const gm = geom(G), eps = gm.Ae / gm.At, b = boundaries(eps), r = pa / p0;
    const out = { inputs: { p0_psig: p0g, p0, pa, T0 }, eps, bounds: boundaryPressures(eps, pa / PSI), At: gm.At, Ae: gm.Ae };
    let M = [], p0loc = [], regime, Me, pe, xs = null, shock = null, exitWave = null;
    const n = gm.x.length;
    if (p0 <= pa * (1 + 1e-9)) {
      regime = "no flow"; M = gm.A.map(() => 0); p0loc = gm.A.map(() => p0); Me = 0; pe = pa;
    } else if (r >= b.r1) {
      regime = "subsonic";
      Me = M_of_p0p(p0 / pa); const Av = gm.Ae / AR(Me);
      M = gm.A.map(A => M_of_AR(A / Av, false)); p0loc = gm.A.map(() => p0); pe = pa;
    } else if (r > b.r2) {
      regime = "shock in nozzle";
      const K = pa * gm.Ae / (p0 * gm.At);   // = (pe/p02)(Ae/A2*) = AR(Me)/p0p(Me), subsonic Me, closed form [T1 ch. 5]
      Me = sq(-1 / (g - 1) + sq(1 / (g - 1) ** 2 + 2 / (g - 1) * Math.pow(2 / (g + 1), (g + 1) / (g - 1)) / (K * K)));
      pe = pa; const p02 = pe * p0p(Me), ratio = p02 / p0;
      const M1 = bisect(m => ns_p0(m) - ratio, 1 + 1e-12, b.Msup);
      const As = gm.At * AR(M1), A2s = gm.At * p0 / p02;
      // shock station on the diverger
      let k = gm.it; while (k < n - 1 && gm.A[k + 1] < As) k++;
      const f = (As - gm.A[k]) / ((gm.A[k + 1] || gm.A[k]) - gm.A[k] || 1);
      xs = gm.x[k] + Math.min(1, Math.max(0, f)) * ((gm.x[k + 1] || gm.x[k]) - gm.x[k]);
      shock = { x: xs, M1, M2: ns_M2(M1), p2p1: ns_p(M1), p02p01: ratio, As_At: As / gm.At };
      for (let i = 0; i < n; i++) {
        if (i <= gm.it) { M.push(M_of_AR(gm.A[i] / gm.At, false)); p0loc.push(p0); }
        else if (gm.x[i] < xs) { M.push(M_of_AR(gm.A[i] / gm.At, true)); p0loc.push(p0); }
        else { M.push(M_of_AR(gm.A[i] / A2s, false)); p0loc.push(p02); }
      }
    } else {
      Me = b.Msup; pe = p0 / p0p(Me);
      for (let i = 0; i < n; i++) { M.push(M_of_AR(gm.A[i] / gm.At, i > gm.it)); p0loc.push(p0); }
      const pr = pa / pe;
      if (Math.abs(pr - 1) <= 0.01) { regime = "design"; exitWave = { type: "parallel jet" }; }
      else if (pr > 1) { regime = "over-expanded"; const o = oblique_from_pratio(Me, pr); exitWave = { type: "oblique shocks", beta_deg: o.beta * 180 / Math.PI, theta_deg: o.theta * 180 / Math.PI, p_ratio: pr }; }
      else { regime = "under-expanded"; const Mj = M_of_p0p(p0 / pa); exitWave = { type: "expansion fans", Mj, turn_deg: (nu(Mj) - nu(Me)) * 180 / Math.PI }; }
    }
    if (regime === "shock in nozzle") exitWave = { type: "subsonic jet" };
    if (regime === "subsonic") exitWave = { type: "subsonic jet" };
    const p = M.map((m, i) => p0loc[i] / p0p(m)), T = M.map(m => T0 / T0T(m));
    out.regime = regime; out.shock = shock; out.exitWave = exitWave;
    out.profile = { x: gm.x, M, p, p_p0: p.map(v => v / p0), T, A: gm.A, w: gm.w };

    // separation estimate, Summerfield p_sep ~ 0.4 pa [R3 via P3, P4]
    out.separation = null;
    if (regime === "over-expanded" || regime === "shock in nozzle") {
      let xsep = null;
      for (let i = gm.it; i < n; i++) if (p[i] < 0.4 * pa) { xsep = gm.x[i]; break; }
      out.separation = xsep === null ? { likely: false } : { likely: true, x: xsep };
    }

    // ---------- 3.6 performance ----------
    const Te = T0 / T0T(Me), Ve = Me * sq(g * R * Te);
    let mdot;
    if (regime === "no flow") mdot = 0;
    else if (regime === "subsonic") mdot = pe / (R * Te) * Ve * gm.Ae;
    else mdot = sq(g / R) * Math.pow(2 / (g + 1), (g + 1) / (2 * (g - 1))) * p0 * gm.At / sq(T0);
    const Fm = mdot * Ve, Fp = (pe - pa) * gm.Ae;
    let pitot_p = null;
    if (regime !== "no flow") pitot_p = Me > 1 ? pe * pitot(Me) : pe * p0p(Me);
    // friction estimate (Fanno-type, f = 0.003) [T3]: wall shear force and p0 loss
    const f = 0.003; let Ff = 0, dp0 = 0;
    for (let i = 1; i < n; i++) {
      const dx = gm.x[i] - gm.x[i - 1], Mi = 0.5 * (M[i] + M[i - 1]), pi = 0.5 * (p[i] + p[i - 1]);
      const w = 0.5 * (gm.w[i] + gm.w[i - 1]), P = 2 * (w + gm.d), Dh = 4 * w * gm.d / P;
      Ff += f * 0.5 * g * pi * Mi * Mi * P * dx;          // tau_w = f * rho V^2 / 2 = f * g p M^2 / 2
      dp0 += g * Mi * Mi / 2 * 4 * f * dx / Dh;            // dp0/p0 = -g M^2/2 * 4 f dx / Dh
    }
    out.perf = {
      mdot, mdot_gps: mdot * 1e3, scfm: mdot / RHO_STD / 0.0283168 * 60, Me, pe, Te, Ve,
      thrust: Fm + Fp, thrust_momentum: Fm, thrust_pressure: Fp,
      friction: { force_N: Ff, p0_loss_frac: dp0, thrust_frac: (Fm + Fp) > 0 ? Ff / (Fm + Fp) : 0, label: "ESTIMATE" },
      pitot_psia: pitot_p === null ? null : pitot_p / PSI, pitot_psig: pitot_p === null ? null : (pitot_p - pa) / PSI
    };
    // condensation
    const pvl = (HUMIDITY[inp.humidity] || HUMIDITY["dryer PDP -40 C"])();
    const Tmin = Math.min(...T), imin = T.indexOf(Tmin), pmin = p[imin];
    const S = regime === "no flow" ? 0 : pvl * (pmin / p0) / p_ice(Tmin);
    out.condensation = { supersat: S, T_min: Tmin, warn: S > 1, air_condensation: Tmin < 80 };

    // virtual taps
    out.taps = G.taps.map(t => {
      const x = t.x_mm * 1e-3, pp = interp(gm.x, p, x);
      return { name: t.name, x_mm: t.x_mm, p_psia: pp / PSI, p_psig: (pp - pa) / PSI, M: interp(gm.x, M, x), T: interp(gm.x, T, x) };
    });

    out.struct = structural(G, inp, cal);
    return out;
  }

  // Thrust in newtons, F = mdot*Ve + (pe - pa)*Ae. When a shock sits in the nozzle or the exit is subsonic, pe = pa, so only the momentum term remains.
  function thrustN(G, p0_psig, inp) {
    return solve(G, Object.assign({}, inp || {}, { p0_psig }), {}).perf.thrust;
  }

  // ---------- 3.8 structural ----------
  function structuralAt(G, inp, cal, p0g) {
    cal = cal || {};
    const mat = MATERIALS[inp.material || "acrylic"], q = Math.max(0, p0g) * PSI;
    const b = G.seal_width_mm * 1e-3, t = (inp.t_in || G.window_t_mm / 25.4) * INCH;
    const kp = cal.k_plate || 1;
    const sigma = kp * ROARK.beta_ss * q * b * b / (t * t);
    const defl = ROARK.alpha_ss * q * b ** 4 / (mat.E * 1e6 * t ** 3);
    const n = G.n_bolts, Aseal = G.seal_area_mm2 * 1e-6, Fp = q * Aseal;
    const torque = (inp.torque_inlb || 90) * 0.1129848, Fi = torque / (BOLT.K * BOLT.d);
    const Fproof = BOLT.proof * BOLT.At, C = BOLT.C;
    const pry = G.pry || 1;                         // frame-on-block joint: lever of the gas load about the frame's outer edge
    const sepLoad = n * Fi / Math.max(pry, 1 - C);  // frame lifts when pry * Fp > n Fi (conservative)
    const separated = Fp > sepLoad;
    const Fb = separated ? pry * Fp / n : Fi + C * pry * Fp / n;
    // O-ring gap after separation: extra bolt stretch beyond the separation point
    const Lg = t + 6.35e-3, kb = BOLT.At * BOLT.E / Lg;
    const gap = separated ? pry * (Fp / n - sepLoad / n) / kb : 0;
    const Le = G.bolt_tap_depth_mm * 1e-3, tau = Fb / (0.5 * Math.PI * BOLT.d * Le);
    return {
      q, cover: { sigma, defl, SF: mat.S * 1e6 / Math.max(sigma, 1e-9), cap_ok: mat.cap ? sigma <= mat.cap * 1e6 : null, material: mat.name },
      bolts: { Fp, per_bolt: Fp / n, Fi, Fb, Fproof, SF: Fproof / Fb },
      joint: { separated, SF: Fp > 0 ? sepLoad / Fp : Infinity },
      oring: { gap, allow: ORING_GAP_ALLOW, SF: gap > 0 ? ORING_GAP_ALLOW / gap : Infinity },
      block: { tau, SF: 0.58 * AL.Sy / tau }
    };
  }
  const MODES = [
    ["cover", "Cover plate cracks", s => s.cover.SF],
    ["joint", "Joint separates and leaks", s => s.joint.SF],
    ["oring", "O-ring extrudes", s => s.oring.SF],
    ["bolts", "Bolts yield", s => s.bolts.SF],
    ["block", "Block threads strip", s => s.block.SF]
  ];
  function failurePressure(G, inp, cal, key) {
    const fn = MODES.find(m => m[0] === key)[2], hi = 2000;
    if (fn(structuralAt(G, inp, cal, hi)) >= 1) return null;
    if (fn(structuralAt(G, inp, cal, 0)) < 1) return 0;
    return bisect(p => fn(structuralAt(G, inp, cal, p)) - 1 < 0 ? -1 : 1, 0, hi, 1e-6);
  }
  function structural(G, inp, cal) {
    const s = structuralAt(G, inp, cal, inp.p0_psig);
    s.modes = MODES.map(([k, label, fn]) => ({ key: k, label, SF: fn(s), p_fail: failurePressure(G, inp, cal, k), failed: fn(s) < 1 }));
    const fp = s.modes.filter(m => m.p_fail !== null).sort((a, b) => a.p_fail - b.p_fail);
    s.first = fp.length ? fp[0] : null;
    return s;
  }

  const api = { g, R, PSI, T0T, p0p, AR, M_of_AR, M_of_p0p, ns_p, ns_M2, ns_T, ns_p0, pitot, nu, oblique_from_pratio,
    p_ice, p_liq, HUMIDITY, MATERIALS, ROARK, BOLT, ORING_GAP_ALLOW, boundaries, boundaryPressures, geom, solve,
    structuralAt, failurePressure, MODES, thrustN };
  if (typeof module !== "undefined") module.exports = api; else root.Nozzle = api;
})(typeof window !== "undefined" ? window : this);
