#!/usr/bin/env python3
"""Unidad Zero - ZX Spectrum 48K (jefes del GDD): instrucciones sencillas e ilustradas (PDF A4).
Uso: manual_zx.py carátula.jpg carpeta_de_imágenes salida.pdf
Primera página: la carátula a página completa."""
import sys, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, NextPageTemplate)
from PIL import Image as PImage

COVER, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = A4
RED = colors.HexColor('#D7261E')
YEL = colors.HexColor('#F4D21F')
INK = colors.HexColor('#16161C')
GREY = colors.HexColor('#5A5A66')
TW = W - 30 * mm

st = {
    'h1': ParagraphStyle('h1', fontName='Helvetica-BoldOblique', fontSize=21, leading=25, textColor=RED, spaceAfter=5, spaceBefore=2),
    'h2': ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=12.5, leading=15, textColor=INK, spaceAfter=3, spaceBefore=7),
    'p': ParagraphStyle('p', fontName='Helvetica', fontSize=10.5, leading=14.5, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=5),
    'pc': ParagraphStyle('pc', fontName='Helvetica', fontSize=10.5, leading=14.5, textColor=INK, alignment=TA_CENTER, spaceAfter=4),
    'cap': ParagraphStyle('cap', fontName='Helvetica-Oblique', fontSize=8.5, leading=11, textColor=GREY, alignment=TA_CENTER, spaceAfter=4),
    'cell': ParagraphStyle('cell', fontName='Helvetica', fontSize=9.5, leading=12.5, textColor=INK),
    'cellb': ParagraphStyle('cellb', fontName='Helvetica-Bold', fontSize=9.5, leading=12.5, textColor=INK),
    'big': ParagraphStyle('big', fontName='Helvetica-BoldOblique', fontSize=26, leading=30, textColor=RED, alignment=TA_CENTER),
}


def P(t, s='p'):
    return Paragraph(t, st[s])


def img(name, width):
    p = os.path.join(D, name)
    im = PImage.open(p)
    return Image(p, width=width, height=width * im.height / im.width)


def table(rows, widths, head=True, bold_first=False, pad=3):
    data = [[P(x, 'cellb' if (head and i == 0) or (bold_first and j == 0) else 'cell') if isinstance(x, str) else x
             for j, x in enumerate(r)] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths)
    s = [('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#BBBBC4')),
         ('TOPPADDING', (0, 0), (-1, -1), pad), ('BOTTOMPADDING', (0, 0), (-1, -1), pad)]
    if head:
        s += [('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ECECF2'))]
    t.setStyle(TableStyle(s))
    return t


def grid(cells, cols, width, pad=4):
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    for r in rows:
        while len(r) < cols:
            r.append('')
    t = Table(rows, colWidths=[width / cols] * cols)
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                           ('LEFTPADDING', (0, 0), (-1, -1), pad), ('RIGHTPADDING', (0, 0), (-1, -1), pad),
                           ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


def cover(c, doc):
    c.setFillColor(colors.black)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    im = PImage.open(COVER)
    r = min(W / im.width, H / im.height)
    w, h = im.width * r, im.height * r
    c.drawImage(COVER, (W - w) / 2, (H - h) / 2, w, h)


def body(c, doc):
    c.saveState()
    c.setFillColor(INK)
    c.rect(0, H - 14 * mm, W, 14 * mm, fill=1, stroke=0)
    c.setFillColor(RED)
    c.rect(0, H - 15.5 * mm, W, 1.5 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont('Helvetica-BoldOblique', 13)
    c.drawString(15 * mm, H - 9.5 * mm, 'UNIDAD ZERO')
    c.setFillColor(YEL)
    c.setFont('Helvetica-Bold', 9)
    c.drawRightString(W - 15 * mm, H - 9.3 * mm, 'ZX SPECTRUM 48K  ·  INSTRUCCIONES')
    c.setFillColor(GREY)
    c.setFont('Helvetica', 8)
    c.drawString(15 * mm, 9 * mm, '© 2026 Tony C. Ware')
    c.drawRightString(W - 15 * mm, 9 * mm, str(doc.page))
    c.restoreState()


story = [NextPageTemplate('body'), PageBreak()]

# ---------------------------------------------------------------- misión, cargar, controles
story += [P('LA ÚLTIMA MISIÓN', 'h1'),
          P('Titanio Alfa, un león de guerra cibernético, se ha hecho con el Nexo V y con el trono de Sov XII, que paga '
            'una recompensa a quien lo derribe. Solo uno acepta el encargo: <b>Unidad Zero</b>, robot cazarrecompensas, '
            'con su propulsor a la espalda y dos cañones que disparan hacia delante y hacia atrás.'),
          P('Cinco fases le separan del trono. Al final de las cuatro primeras espera una <b>Centinela</b>, la nave núcleo, '
            'cada vez mejor armada (Mk I a Mk IV). En la quinta, el propio <b>Titanio Alfa</b>.'),
          grid([img('zx_title.png', TW / 2 - 8), img('zx_ph1.png', TW / 2 - 8)], 2, TW),
          P('El título y la fase 1.', 'cap'),
          P('CARGAR', 'h2'),
          P('Inserta la cinta <b>UNIDADZERO_JEFES_GDD.TAP</b> y teclea <b>LOAD ""</b> y ENTER (en un 128K, desde el modo 48 BASIC '
            'o con el cargador). El juego arranca solo. En el título, <b>izquierda</b> o <b>derecha</b> eligen la dificultad '
            '(<b>Normal</b> o <b>Experto</b>) y el <b>disparo</b> empieza la partida.'),
          P('CONTROLES', 'h2'),
          table([['Acción', 'Teclado', 'Kempston'],
                 ['Mover', 'Q arriba · A abajo · O izquierda · P derecha', 'palanca'],
                 ['Disparo a la derecha', 'ESPACIO', 'fuego'],
                 ['Disparo a la izquierda', 'M', '—'],
                 ['Pausa', 'H', '—']],
                [45 * mm, 85 * mm, TW - 130 * mm], bold_first=True),
          Spacer(1, 4),
          P('<b>Cada botón dispara siempre hacia su lado</b>, mire hacia donde mire Unidad Zero. La interfaz Kempston se detecta sola.'),
          PageBreak()]

# ---------------------------------------------------------------- marcador, armas, enemigos
story += [P('EL MARCADOR', 'h1'),
          P('Arriba, los puntos (<b>1UP</b>) y el récord (<b>HI</b>). Abajo, las <b>VIDAS</b>, el nivel del <b>ARMA</b> (1 a 3) y '
            'la <b>FASE</b>. Una <b>S</b> al lado indica que el escudo está puesto, y una <b>M</b> que el misil está listo.'),
          P('Se empieza con 3 vidas y se gana una más a los <b>20.000</b> y a los <b>60.000</b> puntos. Tras perder una vida, '
            'Unidad Zero parpadea unos instantes en los que nada le hace daño. En <b>Experto</b> los jefes aguantan más y atacan más a menudo.'),
          P('ARMAS Y CÁPSULAS', 'h1'),
          P('Algunos enemigos sueltan una cápsula al caer; hay que recogerla.'),
          table([['', '', ''],
                 [img('s_capP.png', 11 * mm), '<b>P</b>', 'Sube el arma un nivel. Con el arma al máximo, da el misil.'],
                 [img('s_capS.png', 11 * mm), '<b>S</b>', 'Escudo: aguanta un impacto.'],
                 [img('s_shot.png', 11 * mm), '<b>Arma 1-3</b>', 'Un trazo fino, dos trazos finos o dos gruesos (el doble de daño).'],
                 [img('s_missile.png', 11 * mm), '<b>Misil</b>', 'Sale con cada ráfaga, recorre el suelo y revienta contra las torretas.']],
                [16 * mm, 24 * mm, TW - 40 * mm], head=False, pad=1),
          Spacer(1, 3),
          P('Al perder una vida el arma baja un nivel y, si deja de estar al máximo, se pierde el misil.'),
          P('ENEMIGOS', 'h1')]
FAM = [('bat', 'Murciélago', '100', 'Vuela en arco.'),
       ('wasp', 'Avispa', '100', 'Zigzaguea y dispara.'),
       ('wolf', 'Lobo', '250', 'Cruza la pantalla en línea recta.'),
       ('scorpion', 'Escorpión', '250', 'En el suelo; dispara.'),
       ('serpent', 'Serpiente', '250', 'Ondula y dispara.'),
       ('lion', 'León menor', '500', 'Lanza un abanico de 3 balas.'),
       ('flower', 'Flor-torreta', '500', 'Clavada en el suelo; se abre y dispara.')]
rows = [['', 'Enemigo', 'Puntos', 'Cómo ataca']]
for k, n, pts, a in FAM:
    rows.append([img(f's_{k}.png', 9 * mm), f'<b>{n}</b>', pts, a])
story += [table(rows, [14 * mm, 32 * mm, 18 * mm, TW - 64 * mm], pad=1),
          Spacer(1, 3), P('Las balas enemigas no se pueden destruir: hay que esquivarlas.'), PageBreak()]

# ---------------------------------------------------------------- fases
story += [P('LAS CINCO FASES', 'h1')]
PH = [('1', 'CIUDAD EN RUINAS', 'Murciélagos en el aire; lobos y escorpiones abajo.'),
      ('2', 'FLORES CARNÍVORAS', 'Lianas, flores-torreta, avispas y serpientes.'),
      ('3', 'INTERIOR DE VOLCÁN', 'Los géiseres avisan antes de soltar el chorro: el chorro mata.'),
      ('4', 'PASILLO DEL NEXO', 'Un corredor estrecho de pared a pared.'),
      ('5', 'TRONO DE SOV XII', 'Calaveras y columnas hasta la sala de Titanio Alfa.')]
cells = []
for n, name, txt in PH:
    cells.append([img(f'zx_ph{n}.png', TW / 2 - 10), P(f'<b>FASE {n} · {name}</b>', 'pc'), P(txt, 'cap')])
cells.append([img('zx_victory.png', TW / 2 - 10), P('<b>¡VICTORIA!</b>', 'pc'), P('Derriba a Titanio Alfa y cobra la recompensa.', 'cap')])
story += [grid(cells, 2, TW), PageBreak()]

# ---------------------------------------------------------------- jefes
story += [P('LOS JEFES', 'h1'),
          P('Al final de cada fase el scroll se para en una sala negra con dos líneas. El jefe espera a la derecha.'),
          P('CENTINELA Mk I · II · III · IV', 'h2'),
          P('La nave núcleo sube y baja para alinear su canal con Unidad Zero y dispara desde sus cañones. En el canal hay '
            '<b>compuertas amarillas</b> (2, 3, 4 y 4 según el Mk) que caen a tiros, de fuera hacia dentro. Sin compuertas queda '
            'el <b>núcleo</b>: solo recibe daño cuando está <b>abierto</b> (círculo rojo). El casco absorbe los disparos.'),
          grid([[img('b1c.png', TW / 3 - 6), P('Mk I, núcleo cerrado', 'cap')],
                [img('b1o.png', TW / 3 - 6), P('Mk I, núcleo abierto', 'cap')],
                [img('b2.png', TW / 3 - 6), P('Mk II', 'cap')],
                [img('b3.png', TW / 3 - 6), P('Mk III', 'cap')],
                [img('b4.png', TW / 3 - 6), P('Mk IV', 'cap')],
                [img('b5.png', TW / 3 - 6), P('Titanio Alfa', 'cap')]], 3, TW, 3),
          P('TITANIO ALFA', 'h2'),
          P('El león de guerra ocupa la pared del trono. Su <b>ojo</b> se abre y se cierra: solo abierto recibe daño. Cuando '
            '<b>ruge</b>, abre la boca en rojo y lanza un abanico de balas; herido, suelta además una <b>llamarada</b> amarilla. '
            'Los dos <b>emisores</b> de la melena (arriba y abajo) disparan hasta que los destruyes disparando a su altura.'),
          grid([[img('b5j.png', TW / 3 - 6), P('Rugido', 'cap')],
                [img('b5e.png', TW / 3 - 6), P('Ojo abierto', 'cap')],
                [img('b5x.png', TW / 3 - 6), P('Emisores destruidos', 'cap')]], 3, TW, 3),
          Spacer(1, 8),
          P('<b>Unidad Zero</b> · ZX Spectrum 48K · Diseño, gráficos y música: <b>Tony C. Ware</b>', 'pc'),
          P('© 2026 TONY C. WARE', 'big')]

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=22 * mm, bottomMargin=16 * mm,
                      title='Unidad Zero - ZX Spectrum - Instrucciones', author='Tony C. Ware')
fr = Frame(15 * mm, 16 * mm, TW, H - 38 * mm, id='f')
doc.addPageTemplates([PageTemplate('cover', frames=[Frame(0, 0, W, H, id='c')], onPage=cover),
                      PageTemplate('body', frames=[fr], onPage=body)])
doc.build([Spacer(1, 1)] + story)
print('ok', OUT)
