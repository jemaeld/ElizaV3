"""
soltar.py -- ventanita para ARRASTRAR archivos a Eliza.

La abre Eliza (/drop, 'd' en /scan_acd, Ctrl+D en el explorador) como un
proceso aparte. No guarda nada: cada archivo o carpeta que se suelta se
manda a Eliza por stdout (una línea JSON) y Eliza lo procesa con su flujo
de siempre (registro ACD, /add).

    ┌ ELIZA · soltar ──────────────────────┐
    │  ┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐   │
    │    Arrastra aquí                     │
    │    ACD · L5K · VNC · LNK · EXE · VMX │
    │    o una carpeta                     │
    │  └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘   │
    │  ✓ L31E125 v3.ACD                     │
    │  [Examinar…]          [x] Siempre visible │
    └──────────────────────────────────────┘

El arrastre usa la API de Windows (DragAcceptFiles / WM_DROPFILES) con
ctypes: no necesita librerías extra. Se cierra sola si Eliza se cierra.
"""

import json
import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog

FONDO, VERDE, VERDE_OSCURO, AMBAR, GRIS = "#0a0a0a", "#00ff66", "#0b5d2a", "#ffcc33", "#8a8a8a"
FUENTE = ("Consolas", 10)
TIPOS = (("Archivos para Eliza", "*.acd *.ACD *.l5k *.L5K *.vnc *.lnk *.exe *.vmx"), ("Todos", "*.*"))


def enviar(ruta):
    """Una línea JSON por archivo; Eliza la lee de nuestro stdout."""
    try:
        sys.stdout.write(json.dumps({"ruta": ruta}) + "\n")
        sys.stdout.flush()
        return True
    except (OSError, ValueError):   # Eliza ya no está
        return False


# ---------------------------------------------------------
# Arrastrar y soltar con la API de Windows
def activar_arrastre(ventana, al_soltar):
    """Hace que la ventana acepte archivos arrastrados desde el Explorador.
    Devuelve False si no se pudo (no es Windows, o falló la API)."""
    if os.name != 'nt':
        return False
    import ctypes
    from ctypes import wintypes

    user32, shell32 = ctypes.windll.user32, ctypes.windll.shell32
    LRESULT = ctypes.c_ssize_t
    WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    WM_DROPFILES, GWLP_WNDPROC = 0x0233, -4

    set_long = getattr(user32, 'SetWindowLongPtrW', None) or user32.SetWindowLongW
    set_long.restype = ctypes.c_void_p
    set_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
    user32.CallWindowProcW.restype = LRESULT
    user32.CallWindowProcW.argtypes = [ctypes.c_void_p, wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
                                       wintypes.LPARAM]
    shell32.DragQueryFileW.restype = wintypes.UINT
    shell32.DragQueryFileW.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_wchar_p, wintypes.UINT]
    shell32.DragFinish.argtypes = [ctypes.c_void_p]
    shell32.DragAcceptFiles.argtypes = [wintypes.HWND, wintypes.BOOL]
    # Que funcione aunque Eliza corra como administrador (UIPI bloquea el arrastre).
    try:
        user32.ChangeWindowMessageFilterEx.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.DWORD,
                                                       ctypes.c_void_p]
    except AttributeError:
        pass

    ventana.update_idletasks()
    hwnd = ventana.winfo_id()
    try:
        marco = int(ventana.wm_frame(), 16)
    except (ValueError, tk.TclError):
        marco = hwnd
    anteriores = {}

    def procedimiento(h, mensaje, wparam, lparam):
        if mensaje == WM_DROPFILES:
            rutas = []
            total = shell32.DragQueryFileW(wparam, 0xFFFFFFFF, None, 0)
            for i in range(total):
                largo = shell32.DragQueryFileW(wparam, i, None, 0) + 1
                buffer = ctypes.create_unicode_buffer(largo)
                shell32.DragQueryFileW(wparam, i, buffer, largo)
                rutas.append(buffer.value)
            shell32.DragFinish(wparam)
            ventana.after(0, al_soltar, rutas)
            return 0
        return user32.CallWindowProcW(anteriores[h], h, mensaje, wparam, lparam)

    callback = WNDPROC(procedimiento)
    ventana._eliza_wndproc = callback   # que no lo recoja el recolector de basura
    for h in {hwnd, marco}:
        shell32.DragAcceptFiles(h, True)
        try:
            for msg in (WM_DROPFILES, 0x004A, 0x0049):   # WM_DROPFILES, WM_COPYDATA, WM_COPYGLOBALDATA
                user32.ChangeWindowMessageFilterEx(h, msg, 1, None)
        except AttributeError:
            pass
        anteriores[h] = set_long(h, GWLP_WNDPROC, ctypes.cast(callback, ctypes.c_void_p))
    return True


# ---------------------------------------------------------
class VentanaSoltar:
    def __init__(self, raiz):
        self.raiz = raiz
        raiz.title("ELIZA · soltar")
        raiz.configure(bg=FONDO)
        raiz.geometry("380x260")
        raiz.minsize(300, 220)
        raiz.attributes("-topmost", True)

        self.lienzo = tk.Canvas(raiz, bg=FONDO, highlightthickness=0, height=130)
        self.lienzo.pack(fill="x", padx=12, pady=(12, 6))
        self.lienzo.bind("<Configure>", lambda e: self.dibujar())
        self.lienzo.bind("<Button-1>", lambda e: self.examinar())

        self.lista = tk.Listbox(raiz, bg=FONDO, fg=VERDE, font=FUENTE, height=3, borderwidth=0,
                                highlightthickness=0, selectbackground=FONDO, activestyle="none")
        self.lista.pack(fill="both", expand=True, padx=14)

        abajo = tk.Frame(raiz, bg=FONDO)
        abajo.pack(fill="x", padx=12, pady=(2, 10))
        tk.Button(abajo, text="Examinar…", command=self.examinar, bg=VERDE_OSCURO, fg="white",
                  activebackground=VERDE, relief="flat", font=FUENTE, padx=10).pack(side="left")
        self.encima = tk.BooleanVar(value=True)
        tk.Checkbutton(abajo, text="Siempre visible", variable=self.encima, command=self.cambiar_encima,
                       bg=FONDO, fg=GRIS, selectcolor=FONDO, activebackground=FONDO, activeforeground=VERDE,
                       font=FUENTE).pack(side="right")

        self.resaltado = False
        self.arrastre = activar_arrastre(raiz, self.soltados)
        raiz.bind("<Escape>", lambda e: raiz.destroy())
        self.dibujar()

    def dibujar(self):
        c = self.lienzo
        c.delete("all")
        ancho, alto = max(c.winfo_width(), 200), max(c.winfo_height(), 100)
        color = AMBAR if self.resaltado else VERDE
        c.create_rectangle(3, 3, ancho - 3, alto - 3, outline=color, dash=(6, 4), width=2)
        if self.arrastre:
            titulo, detalle = "Arrastra aquí", "ACD · L5K · VNC · LNK · EXE · VMX\no una carpeta"
        else:
            titulo, detalle = "Clic para elegir archivos", "(arrastrar no está disponible aquí)"
        c.create_text(ancho / 2, alto / 2 - 18, text=titulo, fill=color, font=("Consolas", 14, "bold"))
        c.create_text(ancho / 2, alto / 2 + 16, text=detalle, fill=GRIS, font=FUENTE, justify="center")

    def cambiar_encima(self):
        self.raiz.attributes("-topmost", self.encima.get())

    def examinar(self):
        rutas = filedialog.askopenfilenames(parent=self.raiz, title="Archivos para Eliza", filetypes=TIPOS)
        if rutas:
            self.soltados(list(rutas))

    def soltados(self, rutas):
        for ruta in rutas:
            ok = enviar(os.path.normpath(ruta))
            self.lista.insert(0, ("✓ " if ok else "× ") + os.path.basename(ruta.rstrip("\\/")) + ("" if ok else " (Eliza cerrada)"))
        while self.lista.size() > 20:
            self.lista.delete(20)
        self.resaltado = True
        self.dibujar()
        self.raiz.after(400, self._apagar)
        self.raiz.lift()

    def _apagar(self):
        self.resaltado = False
        self.dibujar()


def vigilar_eliza(raiz):
    """Si Eliza se cierra, se cierra stdin: cerramos la ventana."""
    def leer():
        try:
            while sys.stdin.readline():
                pass
        except (OSError, ValueError):
            pass
        try:
            raiz.after(0, raiz.destroy)
        except (RuntimeError, tk.TclError):
            pass
    threading.Thread(target=leer, daemon=True).start()


def main():
    raiz = tk.Tk()
    VentanaSoltar(raiz)
    if '--sin-vigilar' not in sys.argv:
        vigilar_eliza(raiz)
    raiz.mainloop()


if __name__ == '__main__':
    main()
