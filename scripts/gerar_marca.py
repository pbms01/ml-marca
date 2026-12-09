"""Gera os arquivos-mestre da marca ML Convergência Digital 2027.

Uso:
    python scripts/gerar_marca.py --fontes CAMINHO_DAS_FONTES

CAMINHO_DAS_FONTES deve conter SpaceGrotesk-Light.ttf, SpaceGrotesk-Medium.ttf
e JetBrainsMono-Regular.ttf (ambas as famílias sob SIL Open Font License 1.1).

Decisões de construção:
- O monograma é definido como linha central (polilinha) e espessura de traço.
  Os SVG de entrega trazem o traço já convertido em contorno (shapely.buffer),
  para que nenhum programa reinterprete junções ou terminais.
- O texto é convertido em contorno a partir das fontes, com shaping HarfBuzz
  (kerning e ligaduras da fonte preservados), para que nenhum arquivo dependa
  de fonte instalada.
- Toda a geometria vive aqui; os arquivos em svg/ e png/ são derivados e podem
  ser regenerados a qualquer momento.
"""

import argparse
import json
from pathlib import Path

import cairosvg
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

RAIZ = Path(__file__).resolve().parent.parent
TOKENS = json.loads((RAIZ / "tokens" / "tokens.json").read_text(encoding="utf-8"))
C = {k: v["$value"] for k, v in TOKENS["cor"].items()}

# Geometria canônica (grade de 200 de altura de caixa)
LINHA = [(0, 200), (0, 0), (100, 110), (200, 0), (200, 200), (330, 200)]
NO = (200, 200)
# (traço, raio do nó) por faixa de uso; abaixo de 48 px o traço engorda
PESOS = {"padrao": (24, 22), "icone": (26, 24), "pequeno": (30, 28), "favicon": (36, 32)}
VB = (-16, -16, 362, 242)  # caixa do monograma com folga para junções e nó


def _fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def poligono_para_path(geom):
    """Converte polígono shapely em atributo d de SVG (regra evenodd)."""
    partes = []
    polys = getattr(geom, "geoms", [geom])
    for p in polys:
        for anel in [p.exterior, *p.interiors]:
            pts = list(anel.coords)[:-1]
            partes.append("M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in pts) + " Z")
    return " ".join(partes)


def traco(peso):
    t, _ = PESOS[peso]
    # cap flat: terminais retos; join round: vértices sem espinho
    return LineString(LINHA).buffer(t / 2, cap_style="flat", join_style="round", quad_segs=24)


def monograma_svg_grupo(cor_traco, cor_no, peso="padrao", mono=False):
    """Grupo SVG do monograma em coordenadas da grade (sem transformação)."""
    _, r = PESOS[peso]
    corpo = traco(peso)
    if mono:
        geo = unary_union([corpo, Point(NO).buffer(r, quad_segs=32)])
        return f'<path d="{poligono_para_path(geo)}" fill="{cor_traco}"/>'
    return (
        f'<path d="{poligono_para_path(corpo)}" fill="{cor_traco}"/>'
        f'<circle cx="{NO[0]}" cy="{NO[1]}" r="{r}" fill="{cor_no}"/>'
    )


class Texto:
    """Texto convertido em contorno, com shaping HarfBuzz e tracking em em."""

    def __init__(self, fonte_path):
        self.tt = TTFont(fonte_path)
        self.gs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm
        blob = hb.Blob.from_file_path(str(fonte_path))
        self.font = hb.Font(hb.Face(blob))

    def contorno(self, s, tamanho, tracking_em=0.0):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern": True, "liga": True})
        esc = tamanho / self.upem
        pen = SVGPathPen(self.gs, ntos=_fmt)
        bpen = BoundsPen(self.gs)
        x = 0.0
        nomes = self.tt.getGlyphOrder()
        n = len(buf.glyph_infos)
        for i, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
            nome = nomes[info.codepoint]
            # y invertido: fonte cresce para cima, SVG para baixo
            m = (esc, 0, 0, -esc, x + pos.x_offset * esc, -pos.y_offset * esc)
            self.gs[nome].draw(TransformPen(pen, m))
            self.gs[nome].draw(TransformPen(bpen, m))
            x += pos.x_advance * esc
            if i < n - 1:
                x += tracking_em * tamanho
        # bounds em coordenadas SVG: (xmin, topo, xmax, base), y relativo à linha de base
        self.ultimo_bounds = bpen.bounds
        return pen.getCommands(), x


def svg_doc(w, h, corpo, titulo, fundo=None):
    bg = f'<rect width="{_fmt(w)}" height="{_fmt(h)}" fill="{fundo}"/>' if fundo else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_fmt(w)} {_fmt(h)}" '
        f'width="{_fmt(w)}" height="{_fmt(h)}" role="img" aria-label="{titulo}">'
        f"<title>{titulo}</title>{bg}{corpo}</svg>\n"
    )


def esquema(tema):
    if tema == "claro":  # para fundo claro
        return dict(traco=C["tinta"], no=C["hash-escuro"], t1=C["tinta"], t2=C["ardosia"],
                    tag=C["ardosia"], fio=C["linha-clara"], fundo=C["papel"])
    return dict(traco=C["papel"], no=C["hash"], t1=C["papel"], t2=C["nevoa"],
                tag=C["hash"], fio=C["linha-escura"], fundo=C["tinta"])


def gerar(fontes, saida_svg, saida_png):
    sg_med = Texto(fontes / "SpaceGrotesk-Medium.ttf")
    sg_lig = Texto(fontes / "SpaceGrotesk-Light.ttf")
    jb = Texto(fontes / "JetBrainsMono-Regular.ttf")
    feitos = []

    def salvar(nome, conteudo, png_w=None, fundo_png=None):
        (saida_svg / f"{nome}.svg").write_text(conteudo, encoding="utf-8")
        feitos.append(f"svg/{nome}.svg")
        if png_w:
            cairosvg.svg2png(bytestring=conteudo.encode(), write_to=str(saida_png / f"{nome}.png"),
                             output_width=png_w, background_color=fundo_png)
            feitos.append(f"png/{nome}.png")

    vx, vy, vw, vh = VB

    # 1. Monograma: bicolor claro e escuro, monocromático tinta e papel
    for tema in ("claro", "escuro"):
        e = esquema(tema)
        g = monograma_svg_grupo(e["traco"], e["no"])
        doc = svg_doc(vw, vh, f'<g transform="translate({-vx},{-vy})">{g}</g>',
                      f"Monograma ML, versão para fundo {tema}")
        salvar(f"ml-monograma-{tema}", doc, 1200, e["fundo"])
    for nome, cor, fundo in (("tinta", C["tinta"], C["papel"]), ("papel", C["papel"], C["tinta"])):
        g = monograma_svg_grupo(cor, cor, mono=True)
        doc = svg_doc(vw, vh, f'<g transform="translate({-vx},{-vy})">{g}</g>',
                      f"Monograma ML monocromático em {nome}")
        salvar(f"ml-monograma-mono-{nome}", doc, 1200, fundo)

    # 2. Assinaturas
    d1, w1 = sg_med.contorno("convergência", 64, -0.02)
    bb1 = sg_med.ultimo_bounds
    d2, w2 = sg_lig.contorno("digital", 64, -0.02)
    bb2 = sg_lig.ultimo_bounds
    d3, w3 = jb.contorno("DIREITO · IA · CRIPTO", 15, 0.14)
    bb3 = jb.ultimo_bounds
    esc_m = 300 / vw  # monograma com 300 px de largura de caixa, como no canvas
    mono_h = vh * esc_m
    margem = 48

    for com_tag in (True, False):
        # baselines relativas: linha 2 a 70 da linha 1; tagline a 40 da linha 2
        b1, b2, b3 = 0, 70, 110
        topo1 = bb1[1]
        base_ult = (bb3 if com_tag else bb2)[3]
        fundo_bloco = (b3 if com_tag else b2) + base_ult
        altura_bloco = fundo_bloco - topo1
        y_centro = mono_h / 2
        y_b1 = y_centro - altura_bloco / 2 - topo1
        x_txt = 300 + 56 + 1 + 56
        largura = x_txt + max(w1, w2, w3 if com_tag else 0) + 2 * margem
        altura = mono_h + 2 * margem
        sufixo = "" if com_tag else "-simples"
        for tema in ("claro", "escuro"):
            e = esquema(tema)
            corpo = (
                f'<g transform="translate({margem},{margem})">'
                f'<g transform="scale({esc_m}) translate({-vx},{-vy})">{monograma_svg_grupo(e["traco"], e["no"])}</g>'
                f'<rect x="{300 + 56}" y="{_fmt(y_centro - 75)}" width="1" height="150" fill="{e["fio"]}"/>'
                f'<path transform="translate({x_txt},{_fmt(y_b1 + b1)})" d="{d1}" fill="{e["t1"]}"/>'
                f'<path transform="translate({x_txt},{_fmt(y_b1 + b2)})" d="{d2}" fill="{e["t2"]}"/>'
                + (f'<path transform="translate({x_txt},{_fmt(y_b1 + b3)})" d="{d3}" fill="{e["tag"]}"/>' if com_tag else "")
                + "</g>"
            )
            doc = svg_doc(largura, altura, corpo, f"ML Convergência Digital, assinatura horizontal, fundo {tema}")
            salvar(f"ml-assinatura-horizontal{sufixo}-{tema}", doc, 2400, e["fundo"])

    # vertical: monograma sobre o descritor, centrado, sem fio
    largura_v = max(300, w1) + 2 * margem
    topo1 = bb1[1]
    base2 = bb2[3]
    y_txt = margem + mono_h + 40 - topo1
    altura_v = y_txt + 70 + base2 + margem
    for tema in ("claro", "escuro"):
        e = esquema(tema)
        xm = (largura_v - 300) / 2
        corpo = (
            f'<g transform="translate({_fmt(xm)},{margem}) scale({esc_m}) translate({-vx},{-vy})">{monograma_svg_grupo(e["traco"], e["no"])}</g>'
            f'<path transform="translate({_fmt((largura_v - w1) / 2)},{_fmt(y_txt)})" d="{d1}" fill="{e["t1"]}"/>'
            f'<path transform="translate({_fmt((largura_v - w2) / 2)},{_fmt(y_txt + 70)})" d="{d2}" fill="{e["t2"]}"/>'
        )
        doc = svg_doc(largura_v, altura_v, corpo, f"ML Convergência Digital, assinatura vertical, fundo {tema}")
        salvar(f"ml-assinatura-vertical-{tema}", doc, 1600, e["fundo"])

    # 3. Ícone de app (512) e favicon (64, traço reforçado)
    def icone(lado, raio, peso, largura_rel=0.75):
        esc = lado * largura_rel / vw
        ox = (lado - vw * esc) / 2
        oy = (lado - vh * esc) / 2
        g = monograma_svg_grupo(C["papel"], C["hash"], peso)
        corpo = (f'<rect width="{lado}" height="{lado}" rx="{raio}" fill="{C["tinta"]}"/>'
                 f'<g transform="translate({_fmt(ox)},{_fmt(oy)}) scale({_fmt(esc)}) translate({-vx},{-vy})">{g}</g>')
        return svg_doc(lado, lado, corpo, "Ícone ML")

    ic = icone(512, 116, "icone")
    salvar("ml-icone-app", ic)
    for px in (1024, 512, 192, 180):
        cairosvg.svg2png(bytestring=ic.encode(), write_to=str(saida_png / f"ml-icone-app-{px}.png"), output_width=px)
        feitos.append(f"png/ml-icone-app-{px}.png")

    fav = icone(64, 14, "favicon")
    salvar("ml-favicon", fav)
    tmp = []
    for px in (16, 32, 48):
        alvo = saida_png / f"ml-favicon-{px}.png"
        cairosvg.svg2png(bytestring=fav.encode(), write_to=str(alvo), output_width=px)
        tmp.append(Image.open(alvo))
        feitos.append(f"png/ml-favicon-{px}.png")
    tmp[-1].save(saida_png / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=tmp[:-1])
    feitos.append("png/favicon.ico")
    return feitos


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fontes", required=True, type=Path)
    a = ap.parse_args()
    (RAIZ / "svg").mkdir(exist_ok=True)
    (RAIZ / "png").mkdir(exist_ok=True)
    for f in gerar(a.fontes, RAIZ / "svg", RAIZ / "png"):
        print(f)
