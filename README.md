# UNIDAD ZERO — Primera Edición ZX

**ZX Spectrum 48K · V1.0 · © 2026 Tony C. Ware**

<p align="center"><img src="DOCUMENTACION/Caratula.webp" width="420" alt="Carátula oficial de Unidad Zero Primera Edición ZX"></p>

La última misión. Titanio Alfa ha tomado el Nexo V y el trono de Sov XII. Unidad Zero, robot cazarrecompensas, acepta el encargo de derrotarlo.

Esta edición independiente recupera los diseños de los jefes del GDD original: las cuatro Centinelas y Titanio Alfa, con sus animaciones propias. No sustituye a la [edición multiplataforma](https://github.com/OnRail76/Unidad-Zero).

## Descargas

- [Release V1.0](https://github.com/OnRail76/Unidad-Zero-Primera-Edicion-ZX/releases/tag/v1.0)
- [Cinta TAP](JUEGO/UNIDADZERO_JEFES_GDD.TAP) · [Instantánea SNA](JUEGO/UNIDADZERO_JEFES_GDD.SNA)
- [Instrucciones ilustradas](DOCUMENTACION/UnidadZero_ZX_Instrucciones.pdf) · [Carátula oficial](DOCUMENTACION/Caratula.webp)
- [Banco de fuentes](BANCO/) · [Notas técnicas de esta variante](LEEME.md)

## Jugar

Carga el TAP con `LOAD ""` y ENTER. Selecciona dificultad Normal o Experto con izquierda/derecha y pulsa disparo.

| Acción | Teclado | Kempston |
|---|---|---|
| Mover | Q, A, O, P | Palanca |
| Disparo derecha | Espacio | Fuego |
| Disparo izquierda | M | — |
| Pausa | H | — |

## Galería

![Jefes de la primera edición ZX](JUEGO/galeria_zx_jefes_gdd.png)

## Compilar

Desde `BANCO/`:

```sh
cc -O2 -o tools/zxemu tools/zxemu.c
python3 tools/zxmake.py
```

La compilación de comprobación reproduce exactamente los TAP y SNA suministrados. No se ha comprobado en hardware real durante la preparación de esta release.

© 2026 Tony C. Ware. Diseño, gráficos y música: Tony C. Ware.
