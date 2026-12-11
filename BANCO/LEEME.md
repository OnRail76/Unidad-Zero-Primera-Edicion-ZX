# UNIDAD ZERO · ZX Spectrum 48K · rama «jefes del GDD»

© 2026 Tony C. Ware

Es otra versión del Spectrum, con su propio banco. Juega igual que la v1.0, pero los jefes son los dibujos del GDD del principio, animados: la nave Centinela y la cabeza de león de Titanio Alfa. La v1.0 sigue tal cual en su banco; aquí no se ha tocado nada de ella.

## Cargar

`JUEGO/UNIDADZERO_JEFES_GDD.TAP` en un Spectrum 48K: `LOAD ""`. Controles, fases y todo lo demás son los de la v1.0.

## Qué cambia respecto a la v1.0

### Centinela Mk I-IV

- **Dibujo:** la nave del GDD, de 88×64 píxeles (11×8 celdas).
- **Cada Mk tiene su forma:**
  - Mk II: aletas arriba y abajo.
  - Mk III: torretas.
  - Mk IV: espolones y blindaje.
- **Núcleo:** se abre (ojo rojo) y se cierra (párpados) de verdad.
- **Compuertas:** son parte del dibujo y caen una a una.
- **Color del casco:** blanco, cian, verde o magenta según el Mk, como en la v1.0.

### Titanio Alfa

- **Dibujo:** la cabeza de león cyborg del GDD, entera: 96×144 píxeles (12×18 celdas), toda la altura de la sala. Los remates del muro llegan arriba y abajo hasta las líneas de la sala.
- **Ojo:** se abre y se cierra.
- **Mandíbula:** se abre al rugir (boca roja) y al echar la llamarada (boca amarilla).
- **Emisores:** se apagan al destruirlos.
- **Para dar a los emisores:** basta acertar en la melena a su altura (la segunda y tercera fila de arriba y de abajo). En el dibujo del GDD la melena los tapa, y con un disparo recto no se les podría dar nunca.
- **Tiles fundidos:** para caber en 127 tiles con todos sus estados, se han fundido 38 tiles casi iguales, casi todos de la trama de la melena.

### Lo que no cambia

- La lógica de los jefes es la del núcleo común: vida, ataques, tiempos y puntos. Ese núcleo ya admitía estos tamaños (11 y 12 de ancho) porque así empezó la versión MSX.
- Cambian solo tres cosas: los datos, la geometría de cada jefe (canal, núcleo, ojo, boca, emisores y de dónde salen los disparos, la misma que tenía el MSX original con estos dibujos) y una variable de RAM cambiada de sitio.

## Memoria

Los jefes animados ocupan unos 440 bytes más que los de la v1.0. Para que quepan, la lista `dyn_keys`, de 124 bytes, pasa al hueco sin usar que quedaba antes de la alineación de `pairbuf`. Con eso, el código puede crecer hasta D7FF y la RAM empieza en D800.

| Zona | Uso |
|---|---|
| 5E00h-82B7h | Datos |
| 82B8h-D7E3h | Código, textos, sonido y sprites |
| D800h-FCAAh | RAM |

Quedan 28 bytes libres de código y 85 de RAM.

## Compilar

```
cc -O2 -o tools/zxemu tools/zxemu.c
python3 tools/zxmake.py        # -> build/UNIDADZERO.TAP y build/uzzx.sna
```

- Desde este banco sale exactamente el mismo TAP que el de `JUEGO/`.
- Los jefes se generan en `tools/uz_data_zx.py` (`boss_zx`, a partir de `neutral/art.py`).
- `LEEME_ZX.md` es el LEEME técnico de la versión de Spectrum. Lo que dice de los jefes y de la memoria es el de la v1.0; para esta rama valen los apartados de arriba.

## Instrucciones

`DOCUMENTACION/UnidadZero_ZX_Instrucciones.pdf`: instrucciones ilustradas con la carátula a página completa. Se regeneran con `python3 tools/manual_zx.py docs_zx/caratula.jpg docs_zx salida.pdf` (las capturas y sprites están en `docs_zx/`).

## Comprobado en el emulador de pruebas del banco

- **Partida completa sin tocar nada:** del título a la victoria, pasando por las cinco fases y los cinco jefes.
- **`tools/zx_restos_jefes.py`** (nuevo): quita en mitad de la pelea los sprites, disparos y mensajes, y compara la pantalla con la sala más el jefe tal como debe estar. Sale limpio en los cinco jefes, en todos sus estados:
  - núcleo abierto y cerrado;
  - de cero a cuatro compuertas;
  - ojo y mandíbula de Titanio;
  - cada emisor destruido.
- **`tools/zx_restos.py`:** las cinco fases siguen limpias.
- **Velocidad en las peleas:** igual que la v1.0, 2,00 cuadros por dibujo (1,99 con Titanio).
- **`build/galeria_zx_jefes_gdd.png`:**
  - las cuatro Centinelas;
  - Mk I con el núcleo cerrado y abierto;
  - Titanio en reposo, con la boca abierta, con el ojo abierto y con los dos emisores destruidos.

**Sin probar:** en Fuse o ZEsarUX y en un Spectrum real. El TAP solo se ha comprobado por su estructura.
