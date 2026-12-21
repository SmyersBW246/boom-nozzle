// 1-D theory sweep 5-100 psig for one tier (S6-S8). Usage: node sim/cfd/sweep_1d.js <tier>
const N = require("../app/physics.js"), G = require("../app/geometry.js"), fs = require("fs"), path = require("path");
const T = process.argv[2], rows = ["p0_psig,regime,shock_x_mm,Me,pe_psia,mdot_gps,scfm,Ve,thrust_N,F_mom,F_pres,pitot_psig,cover_SF,first_failure"];
for (let p = 5; p <= 100; p += 5) {
  const R = N.solve(G[T], { p0_psig: p, T0: 293.15, pa_psia: 14.696, material: "acrylic", torque_inlb: 60 }), P = R.perf;
  rows.push([p, R.regime, R.shock ? (R.shock.x * 1e3).toFixed(3) : "", P.Me.toFixed(4), (P.pe / N.PSI).toFixed(3), P.mdot_gps.toFixed(3), P.scfm.toFixed(2),
    P.Ve.toFixed(1), P.thrust.toFixed(3), P.thrust_momentum.toFixed(3), P.thrust_pressure.toFixed(3), P.pitot_psig === null ? "" : P.pitot_psig.toFixed(2),
    R.struct.cover.SF.toFixed(2), R.struct.first ? `${R.struct.first.key}@${R.struct.first.p_fail.toFixed(1)}` : ""].join(","));
}
const out = path.join(__dirname, T, "sweep_1d.csv"); fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, rows.join("\n") + "\n"); console.log(out);
