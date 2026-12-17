"""
receptor.py -- conecta la ventanita de arrastrar (soltar.py) con Eliza.

La ventanita corre como proceso aparte (Tk no debe compartir hilo con la
consola). Cada archivo soltado llega como una línea JSON por su stdout; un
hilo la lee y se la pasa a la app, que la procesa con el flujo de siempre.
Al cerrar Eliza se cierra el stdin de la ventanita y ella se cierra sola.
"""

import json
import os
import subprocess
import sys
import threading

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'soltar.py')


class Receptor:
    def __init__(self, al_recibir, al_fallar=None):
        self.al_recibir = al_recibir      # se llama desde OTRO hilo con la ruta
        self.al_cerrar = al_fallar        # (mensaje) si la ventanita terminó con error
        self.proceso = None

    @property
    def abierta(self):
        return self.proceso is not None and self.proceso.poll() is None

    def abrir(self, python=None):
        """Abre la ventanita. Devuelve (ok, mensaje)."""
        if self.abierta:
            return True, "La ventana para arrastrar ya está abierta."
        sin_consola = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
        try:
            self.proceso = subprocess.Popen(
                [python or sys.executable, SCRIPT], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, creationflags=sin_consola, text=True, encoding='utf-8')
        except OSError as e:
            self.proceso = None
            return False, f"No se pudo abrir la ventana para arrastrar: {e}"
        threading.Thread(target=self._leer, args=(self.proceso,), daemon=True).start()
        return True, "Ventana para arrastrar abierta: suelta ahí ACD, L5K, VNC, LNK, EXE, VMX o carpetas."

    def _leer(self, proceso):
        for linea in proceso.stdout:
            try:
                ruta = json.loads(linea).get('ruta')
            except (ValueError, AttributeError):
                continue
            if ruta:
                self.al_recibir(ruta)
        try:
            codigo = proceso.wait(timeout=5)
            error = ((proceso.stderr.read() if proceso.stderr else '') or '').strip().splitlines()
        except (OSError, subprocess.TimeoutExpired, ValueError, AttributeError):
            codigo, error = None, []
        if self.al_cerrar and codigo not in (0, None):
            self.al_cerrar(error[-1] if error else f"código {codigo}")

    def cerrar(self):
        if self.abierta:
            try:
                self.proceso.stdin.close()
                self.proceso.wait(timeout=2)
            except (OSError, subprocess.TimeoutExpired):
                self.proceso.kill()
        self.proceso = None
