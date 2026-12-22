"""Clamp stack check for OPEN_ISSUES #9 (hand calcs, all tiers).

New stack: the frame lands on the aluminum block (frame_gap = 0) and its window pocket is deeper than the
window by `recess`. The O-ring pushes the window up against the frame lip, so the bolts load metal only and
the acrylic carries gas and O-ring load only.

Model, per unit length of a long side (conservative: one-way span, short ends ignored):
  w     = p * b_seal/2 + O-ring line load        lip load, N/mm
  lip   = cantilever from the pocket edge, load at the INNER lip edge (worst case, tilted window)
  foot  = frame strip outboard of the pocket, preloaded onto the block, checked for decompression at its
          inner edge as an eccentric section (this includes prying)
Run: python design/clamp_calc.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
IN, PSI = 25.4, 6.894757e-3            # mm, MPa
CS = 0.103 * IN                        # O-ring cord
GROOVE = 0.074 * IN                    # new groove depth
RECESS = (0.05, 0.075, 0.10)           # min, nominal, max window clearance
GLAND = (0.074 * IN, 0.080 * IN)       # Parker DC 4-2 gland depth limits
ORING_N_MM = 5.0                       # N/mm, ASSUMED upper-side compression load for .103 cord, 70A, ~25 % squeeze
D, K, K_SCATTER = 0.25 * IN, 0.2, 0.25
AT, PROOF = 0.0318 * IN**2, 85e3 * PSI
SY_AL, ACRYLIC_LONG = 240.0, 10.3      # MPa
TORQUE = 90.0                          # in-lb (was 60; the bolts no longer load the acrylic)


def tier(T, p_psig, torque=TORQUE):
    r = json.load(open(os.path.join(HERE, "..", "fusion", "exports", f"{T}_base", "build_report.json")))
    P, L = r["params"], r["layout"]
    p = p_psig * PSI
    seal = L["groove_inner_half"] + P["groove_w"]             # outer groove edge: conservative seal line
    lip_in = L["wp"] / 2 + P["view_margin"]                   # view opening half width
    win = L["window"][3]
    pocket = win + P["window_clear"]
    edge = L["block"][3]
    ys = sorted({abs(b[1]) for b in L["bolts"]})
    yb = ys[-1]
    xs = sorted(b[0] for b in L["bolts"] if b[1] == yb)
    pitch = max(b - a for a, b in zip(xs, xs[1:]))
    t = P["frame_over"]
    w = p * seal + ORING_N_MM                                  # half of the full width carries to each side
    lip_sigma = 6 * w * (pocket - lip_in) / t**2
    brg = w / (win - lip_in)                                   # window on lip, mean
    # foot decompression at the inner edge, lowest preload
    Fi = torque * 0.1129848e3 / (K * D)
    Fmin = Fi * (1 - K_SCATTER) / pitch
    a = edge - pocket
    c = (edge + pocket) / 2
    # compressive stress at inner edge: N/a + 6 M/a^2, M positive toward inner edge
    eb = c - yb                                                # bolt inboard of the foot centre: +
    s_pre = Fmin / a * (1 + 6 * eb / a)
    ew = c - (win + lip_in) / 2
    s_gas = w / a * (1 + 6 * ew / a)
    pry = (edge - (win + lip_in) / 2) / (edge - yb)            # lever about the frame's outer edge
    lift_SF = Fi * (1 - K_SCATTER) / (w * pitch * pry)
    Fi_old = 60 * 0.1129848e3 / (K * D)
    old_brg = 10 * Fi_old / (2 * (win - lip_in) * (L["window"][1] - L["window"][0]) + 2 * lip_in * (win - lip_in))
    old_lip = 6 * (Fi_old / pitch) * (yb - (win + lip_in) / 2) / t**2
    return dict(tier=T, p=p_psig, w=w, lip=lip_sigma, lip_SF=SY_AL / lip_sigma, brg=brg, brg_SF=ACRYLIC_LONG / brg,
                foot_SF=s_pre / s_gas, lift_SF=lift_SF, pry=pry, bolt_SF=PROOF * AT / (Fi * (1 + K_SCATTER) + w * pitch * pry * 0.25),
                foot_bearing=Fi * (1 + K_SCATTER) / pitch / a, pitch=pitch, Fi=Fi, old_window_bearing=old_brg, old_lip=old_lip)


if __name__ == "__main__":
    for rc in RECESS:
        g = GROOVE + rc
        ok = GLAND[0] <= g <= GLAND[1]
        print(f"recess {rc:.3f} mm: gland {g/IN:.4f} in, squeeze {100*(1-g/CS):.1f} %, Parker range {'OK' if ok else 'FAIL'}")
        assert ok
    out = []
    print("tier psig | lip MPa  SF | window-on-lip MPa  SF | foot edge decompression SF, lift-off SF | bolt SF | foot bearing MPa | OLD window, lip MPa")
    for T in "SML":
        for p in (125, 250):
            r = tier(T, p); out.append(r)
            print(f"{T} {p:4d} | {r['lip']:6.1f} {r['lip_SF']:5.1f} | {r['brg']:5.2f} {r['brg_SF']:5.1f} | {r['foot_SF']:5.2f} {r['lift_SF']:5.2f} | "
                  f"{r['bolt_SF']:4.2f} | {r['foot_bearing']:5.1f} | {r['old_window_bearing']:.0f}, {r['old_lip']:.0f}")
    json.dump(out, open(os.path.join(HERE, "clamp_calc_out.json"), "w"), indent=1)
