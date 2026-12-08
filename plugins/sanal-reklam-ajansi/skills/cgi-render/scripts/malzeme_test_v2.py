"""v2 kartela: zengin prosedürel malzemeler + SMD modül, sıyırma ışıkta (2x kırpım kontrolü).
Kullanım: <venv>/bin/python malzeme_test_v2.py -- cikti=/yol/k.png x=1600 y=800 ornek=48 icerik=/yol/desen.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pxlib as px

A = px.arg({"cikti": "/tmp/kartela2.png", "x": 1600, "y": 800, "ornek": 48, "icerik": ""})
px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"])
px.renk_yonetimi()
px.dunya("#000000", 0)
M = [px.mat_traverten("trav", tohum=3.0), px.mat_mese("mese", tohum=2.0),
     px.mat_mermer("mermer", tohum=1.0), px.mat_bazalt("bazalt", tohum=4.0),
     px.mat_siva("siva"), px.mat_ceviz("ceviz")]
for i, m in enumerate(M):
    x = (i % 3 - 1) * 0.22
    y = (i // 3 - 0.5) * 0.22
    px.kutu(f"k{i}", (0.2, 0.2, 0.02), (x, y, 0), mat=m, pah=0.001, seg=3, taban=True)
if A["icerik"]:
    import bpy
    _im = bpy.data.images.load(A["icerik"], check_existing=True)   # 1 görüntü pikseli = 1 LED
    px.led_modul_pro("mod", icerik=A["icerik"], px=tuple(_im.size), konum=(0.36, 0.05, 0.12),
                     don=(45, 0, 0))
px.alan_isigi("sb", (-0.9, -0.2, 0.25), (0, 0, 0), guc=30, boyut=(0.3, 0.3), k=3200)
px.alan_isigi("ust", (0, -0.2, 1.2), (0, 0, 0), guc=6, boyut=(0.8, 0.8), k=6000)
px.kamera((0.05, -0.55, 0.75), (0.05, 0, 0), mm=50)
px.render(A["cikti"])
