from PyQt5 import QtCore
import numpy as np, socket, time
from typing import Callable

class UdpSender(QtCore.QObject):
    tx_rate = QtCore.pyqtSignal(float)
    def __init__(self, spec: dict, value_getter: Callable[[str], float], parent=None):
        super().__init__(parent)
        self.spec = spec; self.get = value_getter
        self.timer = QtCore.QTimer(self); self.timer.timeout.connect(self._tick)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.addr = (spec["remote_ip"], int(spec["remote_port"])) 
        self.format = spec.get("format", "float32_le")
        self.template = spec.get("vector", {}).get("template", [])
        self._t_last = time.time(); self._sent = 0
    def start(self):
        hz = float(self.spec.get("rate_hz", 100.0))
        self.timer.start(max(1, int(1000.0 / hz))); self._t_last = time.time(); self._sent = 0
    def stop(self): self.timer.stop()
    def send_once(self): self._send()
    def _tick(self):
        self._send(); self._sent += 1
        now = time.time()
        if now - self._t_last >= 0.5:
            self.tx_rate.emit(self._sent / (now - self._t_last))
            self._sent = 0; self._t_last = now
    def _resolve_item(self, item):
        if isinstance(item, (int, float)): return float(item)
        if isinstance(item, str) and item.startswith("$"):
            v = self.get(item[1:]); return float(v) if v is not None else 0.0
        try: return float(item)
        except Exception: return 0.0
    def _send(self):
        vec = [self._resolve_item(x) for x in self.template]
        try:
            if self.format == "float32_le":
                payload = np.asarray(vec, dtype=np.float32).tobytes()
            else:
                payload = (" ".join(f"{x:.6g}" for x in vec)).encode("utf-8")
            self.sock.sendto(payload, self.addr)
        except Exception:
            pass
