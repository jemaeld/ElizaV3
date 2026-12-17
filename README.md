# Eliza V3

Lanzador de herramientas industriales **manejado con teclado**, con
apariencia de consola: VNC, aplicaciones, proyectos ACD, bitácora de turno,
red y monitor de variables Allen-Bradley.

Es la sucesora de [Eliza V2](https://github.com/jemaeld/Eliza), que sigue
operando: las dos pueden convivir en el mismo equipo y apuntar a la misma
carpeta de datos.

> El nombre viene de Zelda **Eliza**beth.

## Instalar

1. Requisito: **Python 3.10+** (python.org, con "Add python.exe to PATH").
2. Copia **`Eliza.bat`** y **`Eliza.py`** a una carpeta **distinta a la de
   V2** (ej. `C:\Eliza3`).
3. Ejecuta `Eliza.bat`. La primera vez descarga la última versión, crea
   `.venv`, instala dependencias y arranca. Eliza pregunta la **carpeta de
   datos**: remota/compartida (la de red) o local.
4. Si esa carpeta tiene datos de **Eliza V2** y todavía no tiene `eliza.db`,
   Eliza ofrece **migrarlos** (una sola vez): VNC, APPS, ACD y configuración.
   La bitácora no se migra (V3 usa los mismos JSON). Los archivos de V2 no se
   tocan.
5. Pide la **contraseña de acceso** (la misma que en V2).

Recomendado: **Windows Terminal** (en Windows 11 viene por defecto). La
consola clásica también funciona.

## Cambio de formato de la base (esquema 2, oct-2026)

La tabla de entradas dejó de usar `info` y `extra` (`info` se unió al
comentario) y ahora guarda **cuándo y quién** abrió cada entrada por última
vez. Una `eliza.db` anterior se convierte **una sola vez** con
[`herramientas/migrar_eliza_db.py`](herramientas/migrar_eliza_db.py), que no
depende de Eliza:

1. En cada PC, `/update` en Eliza. Al reiniciar, Eliza avisa que la base
   tiene el formato anterior y se cierra: es lo esperado.
2. Con Eliza cerrada en **todas** las PCs:
   `python migrar_eliza_db.py "S:\...\carpeta de datos" --simular` (revisa el reporte).
3. `python migrar_eliza_db.py "S:\...\carpeta de datos"` y escribe `MIGRAR`.
   Hace respaldo (`eliza.db.respaldo-...`), verifica renglón por renglón y
   restaura el respaldo si algo no cuadra.
4. Abre Eliza.

## Windows 10 (consola clásica)

La consola clásica de Windows 10 no tiene algunos caracteres que Textual usa
en bordes y barras (se veían como `?`). Si Eliza no corre en Windows
Terminal, los cambia solos por equivalentes seguros. Para forzarlo, en
`eliza_local.json`: `"consola": "simple"` o `"consola": "completa"`.

## Uso

Todo con teclado, desde la línea `ELIZA>`:

| Tecla | Qué hace |
|---|---|
| escribir | filtra la base por nombre, IP o comentario (varias palabras: todas) |
| ↑ ↓ PgUp PgDn | eligen en la tabla |
| Enter | ejecuta la entrada o el comando elegido |
| Tab | completa el nombre |
| `/` | lista los comandos |
| Esc | borra la línea |
| F1 · F5 · Ctrl+L · Ctrl+Q | ayuda · recargar · limpiar registro · salir |

| Comando | Qué hace |
|---|---|
| `/bitacora` | captura un registro (formulario; fecha y hora automáticas) |
| `/bitacora hoy` · `ayer` · `DD` · `MM/DD` · `YYYY-MM-DD` | visor del día: ←/→ cambia de día, n nuevo, Enter editar, Supr borrar, y copiar a Excel, x exportar .tsv |
| `/edit [vnc\|apps\|acd]` | editor de la base: Enter editar, n nueva, Supr borrar, c categoría, o orden; muestra cuándo y quién abrió cada entrada por última vez |
| `/add` | agregar VNC/APPS eligiendo un .vnc/.lnk/.exe en un explorador de consola, un `.vmx` de VMware (categoría VM: nombre y puerto VNC se leen del .vmx), o una **carpeta** con Ctrl+S (categoría DIR: Enter la abre en el Explorador de Windows; un .lnk a carpeta también queda como DIR) |
| `/vm [nombre]` | máquinas virtuales de VMware Workstation con su estado (● corriendo / ○ apagada). Enter: apagada → arranca sin ventana; corriendo → VNC propio de VMware (`127.0.0.1:puerto`). `a` arrancar, `s` apagado limpio, `f` forzar apagado (ambos piden confirmar), `v` VNC, `r` refrescar. En el lanzador, Enter sobre una VM hace lo mismo. Arrancar nunca conecta el VNC solo. `vmrun.exe` se busca en Program Files o en `"vmrun"` de `eliza_local.json` |
| `/scan_acd [carpeta]` | explorador de carpetas con los .ACD/.L5K y su fecha (más reciente primero): Ctrl+S busca en la carpeta (y subcarpetas) y los enlista; Enter sobre un archivo lo registra directo. En la tabla: Enter registrar, a abrir, u ubicación, s explorar. Recuerda la última carpeta. `d` (o Ctrl+D en el explorador) abre la ventana para arrastrar |
| `/drop` | ventanita aparte, siempre encima, para **arrastrar** archivos desde el Explorador de Windows; se cierra con su botón Cerrar o con Esc. Lo que se suelta sigue el flujo de siempre: .ACD/.L5K → formulario de registro y copia a `_acd_store`; .vnc/.lnk/.exe/.vmx o carpetas → formulario de `/add`. Se puede dejar abierta y soltar varios; se cierra sola al salir de Eliza. También con Ctrl+D en el explorador de `/add` |
| `/logix [ip\|nombre]` | **Monitor de variables** Allen-Bradley (ver abajo) |
| `/ip` | la lista muestra los adaptadores con su IP; `/ip LAN 10.0.0.100 [255.255.0.0 \| /16]` IP fija (máscara 255.255.255.0 si no se indica, sin gateway) · `/ip LAN L31E125 [.249]` misma subred del PLC, terminación .250 por defecto · `/ip LAN dhcp`. Pide confirmar; si Windows lo exige, pide permiso de administrador solo para ese cambio |
| `/vnc IP[:puerto]` | conexión VNC al vuelo a cualquier IP (o nombre de equipo), sin guardarla en la base; sin puerto usa el general, con la contraseña VNC configurada |
| VNC con puerto | una entrada VNC puede llevar `host:puerto` (en IP o en `vnc host:puerto`); sin puerto usa el general |
| `/ping` | la lista muestra VNC y ACD (filtra por nombre, IP o comentario); Enter hace ping en ventana aparte |
| `/settings` · `/reload` · `/update` | carpeta de datos · recargar · actualizar |
| `/clear` · `/help` · `/salir` | |

En todas las pantallas: `/` filtra, Esc vuelve.

### Monitor de variables (`/logix`)

Tabla `CONEX | IP | POLL | TAG | VALOR | ESCRITURA | COMENTARIO`, que se
actualiza en vivo. Cada fila es una conexión propia.

| Tecla | Qué hace |
|---|---|
| `a` | agregar tag: asistente con IP, Scope **Principal / Subprograma**, Programa y Tag. Lee del PLC los programas y tags (en segundo plano) y los ofrece mientras escribes: ↓ entra a la lista, → acepta la sugerencia. Pegar `Program:X.Y` lo reparte solo |
| `e` | editar el tag de la fila con el mismo asistente |
| Espacio | conectar / desconectar (`● ON` · `○ OFF` · `× ERR`) |
| Enter / `w` | **escribir** 1..N veces (o continuo) al ritmo del polling, con indicador **IDLE → WORKING n/N → DONE**, progreso y bitácora de cada escritura. Esc cierra la ventana y la escritura sigue |
| `s` | detener todas las escrituras |
| `g` · `l` | guardar / cargar conjuntos de tags en la base (o importar un `.json` de V2) |
| Supr | quitar la fila |

El detalle de la fila seleccionada (error exacto, escritura) va en la línea
de estado de abajo. Cada ciclo escribe y luego lee, así el valor muestra el
efecto de la escritura.

## Datos

La base (VNC, APPS, ACD, configuración, conjuntos de tags) vive en un solo
archivo **`eliza.db`** (SQLite) dentro de la carpeta de datos, junto a
`_acd_store\` (los proyectos ACD siguen siendo archivos, igual que en V2).

La **bitácora** NO va en la base: se queda en `bitacora\YYYY-MM-DD.json`,
un archivo por día, con el **formato exacto de V2** (mismas claves, mismo
orden, mismo formato). V2, V3 y otros programas usan esos archivos a la vez;
el visor de V3 se recarga solo si el archivo del día cambia. Pensado para carpeta de red: transacciones cortas,
reintentos si otro equipo está escribiendo, y sin modo WAL (no es seguro
sobre red).

Migración manual (si se necesita fuera del primer arranque):

```
.venv\Scripts\python.exe app\migrar_v2.py "S:\...\carpeta de datos V2" --simular
.venv\Scripts\python.exe app\migrar_v2.py "S:\...\carpeta de datos V2"
```

## Actualizar

`/update` dentro de Eliza (o `python Eliza.py actualizar`). El repositorio
es público: no requiere token.

## Estado

- [x] **Fase 1**: núcleo, base SQLite, migrador V2→V3, instalador,
      lanzador, primer arranque, contraseña, `/ip` `/ping` `/settings`
      `/reload` `/update`.
- [x] **Fase 2**: editor de la base, alta (VNC/APPS), `/scan_acd`, bitácora.
- [x] **Fase 3**: `/logix` (monitor de variables + escritura 1..N + asistente
      de tags).

## Código

| Archivo | Rol |
|---|---|
| `Eliza.bat` / `Eliza.py` | instalador, lanzador y actualizador |
| `app/eliza3.py` | punto de entrada |
| `app/ui/app.py` | aplicación Textual: lanzador, comandos, arranque |
| `app/ui/modales.py` | ventanas emergentes (menús, contraseña, carpetas) |
| `app/ui/formulario.py` · `app/ui/pantalla.py` | formulario genérico y base de pantallas con tabla |
| `app/ui/editor.py` · `app/ui/alta.py` · `app/ui/explorador.py` | editor de la base, /add y explorador de archivos |
| `app/ui/scan_acd.py` · `app/ui/bitacora.py` | /scan_acd y bitácora |
| `app/ui/logix.py` · `app/ui/logix_tag.py` · `app/ui/logix_escritura.py` | monitor de variables, asistente de tags y ventana de escritura |
| `app/logix_monitor.py` | motor del monitor: un hilo por fila, lectura y escritura 1..N (sin interfaz) |
| `app/ui/tema.tcss` · `app/ui/logo.py` | estilo de consola y logo dorado |
| `app/db.py` | base SQLite (entradas, bitácora, config, registros logix) |
| `app/migrar_v2.py` | migración de un solo uso desde V2 |
| `app/rutas.py` · `app/licencia.py` | carpeta de datos y contraseña de acceso |
| `app/acciones.py` | ejecutar entradas (VNC, apps, ACD) |
| `app/acd_tools.py` · `app/add_tools.py` · `app/bitacora_tools.py` · `app/logix_tools.py` · `app/logix_explorador.py` · `app/network_tools.py` | lógica heredada de V2 |

**Agregar un comando:** en `app/ui/app.py`, método `cmd_xxx(self, arg)` y
una línea en `COMANDOS`.
