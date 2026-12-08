"""Malzeme kartelası: pxlib malzemelerini aynı ışıkta yan yana render eder (look-dev kontrolü).
Kullanım: <venv>/bin/python malzeme_test.py -- cikti=/yol/kartela.png x=1200 y=600 ornek=32"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pxlib as px

A = px.arg({"cikti": "/tmp/kartela.png", "x": 1200, "y": 600, "ornek": 32})
px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"])
px.renk_yonetimi()
px.dunya("#000000", 0)
M = [
    px.mat_tas("mermer", renk1="#D9D6D0", renk2="#ECEAE6", damar="#77726D", damar_yogun=0.7,
               olcek=2.2, cilali=True, puruz=0.12, tohum=5.0, damar_gen=0.05, hale=0.25),
    px.mat_tas("traverten", renk1="#C4B396", renk2="#D6C8AE", damar="#9C8A70", damar_yogun=0.15,
               olcek=4.0, puruz=0.6, tohum=11.0, gozenek=1.6, bant=0.7),
    px.mat_ahsap("mese", acik="#D4B07F", koyu="#7E5832", olcek=2.0, puruz=0.48, yon="X",
                 kaplama=0.1, tohum=3.0),
    px.mat_tas("bazalt", renk1="#2A2B2E", renk2="#36373B", damar="#4A4B50", damar_yogun=0.1,
               olcek=10.0, puruz=0.6, tohum=9.0),
    px.mat_firca_metal("alu", "#C4C8CE", 0.24, 0.8, yon="X"),
    px.mat_ahsap("ceviz", acik="#4A3322", koyu="#24170F", olcek=0.8, puruz=0.42, yon="Z",
                 kaplama=0.15, panel=(0.6, 3.0), tohum=1.0),
]
for i, m in enumerate(M):
    x = (i % 3 - 1) * 0.22
    y = (i // 3 - 0.5) * 0.22
    px.kutu(f"k{i}", (0.2, 0.2, 0.02), (x, y, 0), mat=m, pah=0.002, taban=True)
px.alan_isigi("sb", (-0.3, -0.3, 0.8), (0, 0, 0), guc=40, boyut=(0.6, 0.6), k=5000)
px.kamera((0, -0.05, 1.1), (0, 0, 0), mm=50)
px.render(A["cikti"])
