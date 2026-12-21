import json, urllib.request, urllib.parse, sys, time
UA={"User-Agent":"nozzle-research-script/1.0"}
qs=["Supersonic flow separation in planar nozzles Papamoschou",
"Experimental investigation of separated nozzle flows Hunter",
"Nozzle flow separation Hadjadj Onofri Shock Waves",
"Flow separation in overexpanded supersonic exhaust nozzles Summerfield",
"Condensation in supersonic and hypersonic wind tunnels Wegener Mack",
"Condensation of air and nitrogen in hypersonic wind tunnels Daum Gyarmathy",
"analytical design of an axially symmetric laval nozzle for a parallel and uniform jet Foelsch",
"comparison of minimum length nozzles Argrow Emanuel",
"influence of hole dimensions on static pressure measurements Shaw",
"boundary layer correction supersonic nozzle contour design",
"SU2 open-source suite for multiphysics simulation and design",
"Restricted shock separation in LOX/LH2 rocket engines Frey Hagemann",
"Two-equation eddy-viscosity turbulence models for engineering applications Menter",
"Gmsh 3-D finite element mesh generator built-in pre- and post-processing"]
for q in qs[1:2]+qs[4:]+["Zebiri Piquet Hadjadj shock-induced separation planar nozzle","Shock-induced separation overexpanded planar nozzle experiment schlieren"]:
    time.sleep(4)
    u="https://api.crossref.org/works?rows=2&select=DOI,title,container-title,issued,author,volume,page&query.bibliographic="+urllib.parse.quote(q)
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
        for it in d["message"]["items"]:
            a=it.get("author",[{}]); au=", ".join(x.get("family","") for x in a[:4])
            print(f"Q[{q[:35]}] -> {it['DOI']} | {it.get('title',[''])[0][:90]} | {(it.get('container-title') or [''])[0][:40]} | {it['issued']['date-parts'][0][0]} | v{it.get('volume','')} p{it.get('page','')} | {au}")
    except Exception as e: print("ERR",q,e)
