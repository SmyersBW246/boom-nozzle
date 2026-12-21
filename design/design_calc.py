"""S2 design basis calculator: Mach 1.7 planar C-D nozzle, tiers S/M/L.
Every number in design_basis.md comes from this script (run: python design_calc.py > design_calc_out.md).
Sources: [T1] Anderson MCF; [T4] Roark 8th ed Table 11.4; [R2] Lexan 9034 datasheet; [R4] acrylic datasheet;
[R5] 6061-T6 min properties; [MK05] Murphy & Koop 2005; see design_basis.md source list."""
import math, json, csv
from pathlib import Path
from scipy.optimize import brentq
OUT = Path(__file__).parent
g, R, T0 = 1.4, 287.0, 293.0
PSI = 6894.757; pa = 14.696*PSI                     # A6: 1 atm
Me = 1.7
def AR(M): return (1/M)*((2/(g+1))*(1+(g-1)/2*M*M))**((g+1)/(2*(g-1)))
def p0p(M): return (1+(g-1)/2*M*M)**(g/(g-1))
def T0T(M): return 1+(g-1)/2*M*M
def M_of_AR(a, sup): return brentq(lambda m: AR(m)-a, 1.0+1e-9, 6) if sup else brentq(lambda m: AR(m)-a, 1e-6, 1-1e-9)
def nu(M): return math.sqrt((g+1)/(g-1))*math.atan(math.sqrt((g-1)/(g+1)*(M*M-1)))-math.atan(math.sqrt(M*M-1))
def M_of_nu(n): return brentq(lambda m: nu(m)-n, 1+1e-12, 10)
def ns_p(M): return 1+2*g/(g+1)*(M*M-1)
def ns_M2(M): return math.sqrt((1+(g-1)/2*M*M)/(g*M*M-(g-1)/2))
def ns_p0(M): return ((g+1)*M*M/((g-1)*M*M+2))**(g/(g-1))*((g+1)/(2*g*M*M-(g-1)))**(1/(g-1))
C = math.sqrt(g/R)*(2/(g+1))**((g+1)/(2*(g-1)))   # = 0.0404 SI [T1]
def mdot(p0, Astar): return C*p0*Astar/math.sqrt(T0)
rho_std = 101325/(R*293.15)                        # standard air 20 C, 1 atm (scfm basis, stated)
def scfm(md): return md/rho_std/0.0283168*60
def mu_suth(T): return 1.716e-5*(T/273.15)**1.5*(273.15+110.4)/(T+110.4)

out = {}
ARe = AR(Me); pr = p0p(Me); Tr = T0T(Me)
p0_des = pa*pr; Msub = M_of_AR(ARe, False)
ref = dict(A_Astar=ARe, p0_over_pe=pr, T0_over_Te=Tr, Te_K=T0/Tr, Ve=Me*math.sqrt(g*R*T0/Tr),
           nu_deg=math.degrees(nu(Me)), theta_max_MLN_deg=math.degrees(nu(Me))/2,
           p0_design_psia=p0_des/PSI, p0_design_psig=(p0_des-pa)/PSI,
           p0_shock_exit_psig=(p0_des/ns_p(Me)-pa)/PSI, p0_first_crit_psig=(pa*p0p(Msub)-pa)/PSI,
           M_sub=Msub, p2p1=ns_p(Me), M2=ns_M2(Me), p02p01=ns_p0(Me),
           p0_summerfield_psig=(0.4*pa*pr-pa)/PSI, C_mdot=C)
out["reference"] = ref

# ---------- planar minimum-length nozzle by MOC [T1 Sec 11.7], unit throat half-height ----------
def moc_mln(Mexit, n=120):
    """Planar MLN, sharp corner at (0,1), throat half-height 1 [T1 Sec 11.7].
    Corner fan: theta_i from theta_0 (small) to theta_max = nu_e/2 exactly, so exit nu = nu_e.
    Point (i,j) = C- from corner fan line i  x  C+ reflected from centreline at line j (j<=i):
    K- = 2 theta_i, K+ = -2 theta_j  ->  theta = theta_i - theta_j, nu = theta_i + theta_j."""
    tmax = nu(Mexit)/2; t0 = tmax/(4*n)
    th = [t0 + (tmax-t0)*i/(n-1) for i in range(n)]
    mu = lambda v: math.asin(1/M_of_nu(v))
    P = {}
    for j in range(n):
        for i in range(j, n):
            t, v = th[i]-th[j], th[i]+th[j]
            # C- arrives from (i, j-1), or from the corner for j = 0 (corner state on line i: theta=nu=th[i])
            if j == 0: xa, ya, ta, va = 0.0, 1.0, th[i], th[i]
            else: xa, ya, ta, va = P[(i, j-1)]
            m_minus = math.tan(0.5*((ta-mu(va))+(t-mu(v))))
            if i == j:                       # centreline point, y = 0
                x = xa - ya/m_minus; y = 0.0
            else:                            # C+ arrives from (i-1, j)
                xb, yb, tb, vb = P[(i-1, j)]
                m_plus = math.tan(0.5*((tb+mu(vb))+(t+mu(v))))
                x = (yb-ya+m_minus*xa-m_plus*xb)/(m_minus-m_plus); y = ya+m_minus*(x-xa)
            P[(i, j)] = (x, y, t, v)
    wall = [(0.0, 1.0)]; tw_prev = tmax
    for j in range(n):                       # C+ line j leaves (n-1, j) with uniform state; meets wall
        xb, yb, tb, vb = P[(n-1, j)]
        mw = math.tan(0.5*(tw_prev+tb)); mc = math.tan(tb+mu(vb))
        xw, yw = wall[-1]
        x = (yb-yw+mw*xw-mc*xb)/(mw-mc); y = yw+mw*(x-xw)
        wall.append((x, y)); tw_prev = tb
    return wall
wall = moc_mln(Me)
ref["MLN_exit_halfheight_over_throat_halfheight"] = wall[-1][1]
ref["MLN_length_over_throat_halfheight"] = wall[-1][0]
ref["MLN_exit_ratio_error_pct"] = 100*(wall[-1][1]/ARe-1)   # MOC check vs isentropic A/A*

# ---------- design tiers ----------
# throat width h_t (in-plane, contoured walls) x depth d (milled). Tool limits A2: 1/8" min (3.175 mm), flute 3/8" (9.5 mm)
tiers = {"S": dict(h_t=4.0, d=6.0, contour="wedge", div_half=8.0, port="1/4 NPT", port_id=9.25),
         "M": dict(h_t=5.0, d=8.0, contour="MOC", div_half=None, port="3/8 NPT", port_id=12.5),
         "L": dict(h_t=7.0, d=9.0, contour="MOC", div_half=None, port="1/2 NPT", port_id=15.8)}
P_supply = {"40 psig": 40, "design": ref["p0_design_psig"], "100 psig": 100}
P_max_psig = 125.0                    # receiver max (prompt 5.1); structure checked here and at 2x in FEA
tanks_gal = {"60 gal": 60, "30 gal": 30}
mats = {  # name: (short-term strength MPa, E MPa, long-term cap MPa or None, source)
 "acrylic (cast PMMA)": (69.0, 2758.0, 10.3, "R4: tensile 10,000 psi, E 400,000 psi, continuous <= 1,500 psi"),
 "polycarbonate (Lexan 9034)": (62.1, 2379.0, None, "R2: yield 9,000 psi, E 345,000 psi")}
covers_in = [0.25, 0.375, 0.5, 0.75]
ROARK = dict(SS=(0.7500, 0.1421), CL=(0.5000, 0.0284))  # [T4] Table 11.4 cases 1a / 8a, a/b -> inf: (beta, alpha)
oring_gap = 5.0     # mm, seal centerline offset from plenum wall (O-ring 0.070" CS groove + land) -> S3 refines
for k, t in tiers.items():
    h_t, d = t["h_t"], t["d"]; A = h_t*d*1e-6
    r = dict(t); r["A_star_mm2"] = h_t*d; r["h_exit_mm"] = ARe*h_t
    r["throat_radius_mm"] = 2*h_t
    r["tool_ok"] = h_t >= 3.175*1.15 and d <= 9.5 if k != "L" else h_t >= 6.35*1.1
    r["min_tool_note"] = "1/8 in EM, 3/8 in flute" if k != "L" else "1/4 in EM (assumed 3/4 in flute) at throat; 1/8 in not needed"
    # divergent length
    if t["contour"] == "wedge":
        a = math.radians(t["div_half"]); rc = 2*h_t
        x_arc = rc*math.sin(a); y_arc = rc*(1-math.cos(a))
        r["L_div_mm"] = x_arc + ((r["h_exit_mm"]-h_t)/2 - y_arc)/math.tan(a)
        r["divergence_factor"] = math.sin(a)/a
    else:
        r["L_div_mm"] = ref["MLN_length_over_throat_halfheight"]*h_t/2   # sharp-corner MLN; S3 adds rc=2h_t start arc
        r["divergence_factor"] = 1.0
        with open(OUT/f"moc_wall_{k}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["x_mm_from_throat", "y_mm_halfwidth"])
            for x, y in wall: w.writerow([round(x*h_t/2, 4), round(y*h_t/2, 4)])
    # plenum: M < 0.1 -> A/A* >= AR(0.1)=5.82; use width 7 h_t at same depth
    r["plenum_width_mm"] = 7*h_t; r["plenum_M"] = M_of_AR(7.0, False)
    r["plenum_length_mm"] = 5*h_t + 10
    r["conv_half_angle_deg"] = 30.0
    a30 = math.radians(30); rc_t = 2*h_t   # wall line tangent to the rc = 2 h_t throat arc (matches S3 CAD)
    r["L_conv_mm"] = rc_t*math.sin(a30) + ((r["plenum_width_mm"]-h_t)/2 - rc_t*(1-math.cos(a30)))/math.tan(a30)
    port_A = math.pi/4*t["port_id"]**2
    r["port_A_over_Astar"] = port_A/(h_t*d); r["port_M"] = M_of_AR(port_A/(h_t*d), False)
    # flow at supply pressures
    r["flow"] = {}
    for nm, ps in P_supply.items():
        p0 = (ps*PSI+pa); md = mdot(p0, A)
        pe = p0/pr; F = md*ref["Ve"]*r["divergence_factor"] + (pe-pa)*ARe*A
        r["flow"][nm] = dict(p0_psig=ps, mdot_gps=md*1e3, scfm=scfm(md), thrust_N=F, pe_psia=pe/PSI)
    md_max = mdot(P_max_psig*PSI+pa, A); r["flow"]["125 psig (max)"] = dict(p0_psig=P_max_psig, mdot_gps=md_max*1e3, scfm=scfm(md_max))
    # run time: tank 125 psig -> regulated design p0 + 5 psi regulator drop
    md_des = mdot(p0_des, A); r["runtime_s"] = {}
    p1 = P_max_psig*PSI+pa; p2 = p0_des+5*PSI
    for tn, gal in tanks_gal.items():
        V = gal*3.78541e-3; m1 = p1*V/(R*T0)
        dm_iso = (p1-p2)*V/(R*T0); dm_adi = m1*(1-(p2/p1)**(1/g))
        r["runtime_s"][tn] = dict(isothermal=dm_iso/md_des, adiabatic=dm_adi/md_des)
    # boundary layer estimate (turbulent, flat-plate from converge start; label ESTIMATE)
    p0 = p0_des; Tt = T0/1.2; pt = p0*0.52828; rho_t = pt/(R*Tt); Vt = math.sqrt(g*R*Tt)
    Te = T0/Tr; pe = p0/pr; rho_e = pe/(R*Te); Vee = ref["Ve"]
    x_t = r["L_conv_mm"]*1e-3; x_e = x_t + r["L_div_mm"]*1e-3
    def dstar(x, rho, V, T, M, H):
        Taw_T = 1+0.89*(g-1)/2*M*M                  # adiabatic wall, turbulent recovery factor r = 0.89
        Tref = T*(1+0.032*M*M+0.58*(Taw_T-1))      # Eckert reference temperature [T8]
        rho_ref = rho*T/Tref; Rex = rho_ref*V*x/mu_suth(Tref)
        theta = 0.036*x*Rex**-0.2; return H*theta, Rex
    r["Re_throat_per_mm"] = rho_t*Vt/mu_suth(Tt)*1e-3
    bl = {}
    for H in (1.3, 2.5):          # H range: incompressible to compressible upper bound (sensitivity)
        dst, _ = dstar(x_t, rho_t, Vt, Tt, 1.0, H); dse, Rex = dstar(x_e, rho_e, Vee, Te, Me, H)
        dst_mm, dse_mm = dst*1e3, dse*1e3        # dstar() returns metres; geometry is in mm
        Aeff_t = (h_t-2*dst_mm)*(d-2*dst_mm); Aeff_e = (r["h_exit_mm"]-2*dse_mm)*(d-2*dse_mm)
        are = Aeff_e/Aeff_t
        bl[f"H={H}"] = dict(dstar_throat_mm=dst*1e3, dstar_exit_mm=dse*1e3, AR_eff=are, Me_eff=M_of_AR(are, True))
    r["BL"] = bl
    # cover plate: pressurised width = plenum width + 2*gap (inside O-ring), long plate
    b = r["plenum_width_mm"] + 2*oring_gap; q = P_max_psig*PSI*1e-6   # MPa
    r["seal_width_b_mm"] = b; r["cover"] = {}
    for mn, (S, E, cap, src) in mats.items():
        for tin in covers_in:
            tt = tin*25.4; s_ss = ROARK["SS"][0]*q*b*b/tt**2; s_cl = ROARK["CL"][0]*q*b*b/tt**2
            w_ss = ROARK["SS"][1]*q*b**4/(E*tt**3)
            sf = S/s_ss; ok = sf >= 4 and (cap is None or s_ss <= cap)
            r["cover"][f"{mn} {tin} in"] = dict(sigma_SS_MPa=s_ss, sigma_clamped_MPa=s_cl, SF_vs_strength=sf,
                within_longterm_cap=(None if cap is None else s_ss <= cap), defl_mm=w_ss, defl_pct_depth=100*w_ss/d, PASS=ok)
    # O-ring enclosed area -> bolt load
    Lseal = r["plenum_length_mm"] + r["L_conv_mm"] + r["L_div_mm"] + 2*oring_gap + 10
    Aseal = Lseal*b; Fp = q*Aseal                      # N
    r["seal_area_mm2"] = Aseal; r["pressure_force_N"] = Fp
    # bolts pass through an aluminium clamp frame, not the plastic (R4 warning); 1/4-20 UNC grade 5
    # proof 85 ksi x tensile stress area 0.0318 in^2 (SAE J429 / ASME B1.1 values; S3 confirms)
    n_b = 10; F_proof = 85e3*0.0318*4.44822
    r["bolts"] = dict(n=n_b, size="1/4-20 UNC gr5", load_per_bolt_N=Fp/n_b, proof_N=F_proof, SF_proof=F_proof/(Fp/n_b))
    out[k] = r

# ---------- condensation [P8], ice saturation over 186 K [MK05] ----------
def p_ice(T): return math.exp(9.550426-5723.265/T+3.53068*math.log(T)-0.00728332*T)
def p_liq(T): return math.exp(54.842763-6763.22/T-4.21*math.log(T)+0.000367*T+math.tanh(0.0415*(T-218.8))*(53.878-1331.22/T-9.44523*math.log(T)+0.014025*T))
cond = {}
for nm, pv_line in (("saturated at 20 C", p_liq(293.15)), ("dryer PDP -40 C", p_ice(233.15)), ("dryer PDP -70 C", p_ice(203.15))):
    omega = 0.622*pv_line/p0_des; pv_exit = pv_line/pr
    q = omega*2.83e6; cond[nm] = dict(pv_line_Pa=pv_line, specific_humidity=omega, supersat_exit=pv_exit/p_ice(T0/Tr),
                                    heat_release_frac_of_cpT0=q/(1004.5*T0))
out["condensation"] = cond

# ---------- noise estimate (Lighthill-type acoustic efficiency; ESTIMATE) ----------
noise = {}
for k in tiers:
    md = out[k]["flow"]["design"]["mdot_gps"]*1e-3; Pj = 0.5*md*ref["Ve"]**2
    for eta in (1e-3, 1e-2):
        Wa = eta*Pj; Lw = 10*math.log10(Wa/1e-12); spl1 = Lw-10*math.log10(4*math.pi*1.0**2)
        noise[f"{k} eta={eta:g}"] = dict(jet_power_W=Pj, Lw_dB=Lw, SPL_1m_dB=spl1, SPL_3m_dB=Lw-10*math.log10(4*math.pi*9))
out["noise"] = noise
json.dump(out, open(OUT/"design_calc_out.json", "w"), indent=1, default=float)

# ---------- print ----------
f3 = lambda v: f"{v:.4g}" if isinstance(v, float) else str(v)
print("## Reference (gamma 1.4, T0 293 K, pa 14.696 psia)")
for kk, v in ref.items(): print(f"- {kk}: {f3(v)}")
for k in tiers:
    r = out[k]; print(f"\n## Tier {k}")
    for kk, v in r.items():
        if isinstance(v, dict):
            print(f"- {kk}:")
            for k2, v2 in v.items(): print(f"  - {k2}: " + (", ".join(f"{a}={f3(b)}" for a, b in v2.items()) if isinstance(v2, dict) else f3(v2)))
        else: print(f"- {kk}: {f3(v)}")
print("\n## Condensation"); [print(f"- {a}: " + ", ".join(f"{x}={f3(y)}" for x, y in b.items())) for a, b in cond.items()]
print("\n## Noise (estimate)"); [print(f"- {a}: " + ", ".join(f"{x}={f3(y)}" for x, y in b.items())) for a, b in noise.items()]
