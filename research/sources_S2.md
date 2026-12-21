# S2 material sources (opened 2026-12-20)
- R2 Lexan 9034 datasheet (SABIC, distributor copy) https://www.usplastic.com/catalog/files/specsheets/LExan%209034%20-%20Sabic.pdf - OPENED: yield 9,000 psi, ult 9,500, E 345,000 psi, flex 13,500 psi, Poisson 0.37
- R4 Cast acrylic product info (Interstate Plastics) https://www.interstateplastics.com/materialspecs/cast-acrylic-product-info-062718.pdf - OPENED: tensile 10,000 psi, E 400,000 psi, flex 16,500 psi; "continuously imposed design loads should not exceed 1,500 psi"; also says acrylic should not be fastened with bolts but installed in frames -> FLAG for bolted acrylic cover (use clamp frame or PC)
- R4b same text: https://www.builditsolar.com/References/Glazing/physicalpropertiesAcrylic.pdf (OPENED)
- R1 Stachiw PDF: URL returns HTML (blocked) - NOT verified; use R4 1,500 psi cap instead, mention Stachiw 1,000 psi as unverified conservative figure
- R5 6061-T6: typical yield 276 MPa / UTS 310 MPa / E 68.9 GPa (ASM data via search summary); minimum T6 yield 240 MPa, UTS 290 MPa (Wikipedia 6061 citing ASTM B209) - search summary only; use minimums
- MK05 Murphy & Koop (2005) QJRMS 131, 1539-1565, doi:10.1256/qj.04.94 - RESOLVED via doi.org CSL-JSON 2026-12-20 (title, authors, pages match)

## S3 sources (opened 2026-12-20)
- R6 Parker Hannifin, *Parker O-Ring Handbook* ORD 5700, Design Chart 4-2 "O-Ring Face Seal Glands", p. 4-14 (copy: wp.optics.arizona.edu/optomech/.../Parker-O-ring-handbook.pdf, text extracted and read). Values used:
  - .070 +/-.003 CS: L .050-.054, squeeze 19-32%, G gas/vacuum .084-.089, liquids .101-.107, R .005-.015
  - .103 +/-.003 CS: L .074-.080, squeeze .020-.032 (20-30%), G gas/vacuum .120-.125, liquids .136-.142, R .005-.015  <- used
  - .139 +/-.004 CS: L .101-.107, squeeze 20-30%, G gas .158-.164, liquids .177-.187, R .010-.025
  - Internal pressure: groove sized by its OUTSIDE (O-ring OD bears on outer groove wall); surface finish 16 RMS for gases; break corners ~.005 R.
- Parker face-type seal web page (parker.com oring-ehandbook "Face Type Seals", search summary only): inside corner radius of a non-circular groove path >= 3x CS, ideally 6x.
