from PyQt5 import QtCore
from PyQt5.QtNetwork import QUdpSocket, QHostAddress
import numpy as np

from .utils import parse_floats

class UdpSource(QtCore.QObject):
    vector = QtCore.pyqtSignal(np.ndarray)
    def __init__(self, spec: dict, parent=None):
        super().__init__(parent)
        self.spec = spec
        self.sock = QUdpSocket(self)
        ip = spec.get("bind_ip", "0.0.0.0")
        port = int(spec["port"])
        addr = QHostAddress.AnyIPv4 if ip in ("0.0.0.0", "", None) else QHostAddress(ip)
        if not self.sock.bind(addr, port):
            raise RuntimeError(f"Could not bind UDP {ip}:{port}")
        self.sock.readyRead.connect(self._on_ready)
    @QtCore.pyqtSlot()
    def _on_ready(self):
        fmt = self.spec.get("format", "float32_le")
        prefer_binary = (fmt == "float32_le")
        while self.sock.hasPendingDatagrams():
            size = self.sock.pendingDatagramSize()
            data, host, port = self.sock.readDatagram(size)
            vec = parse_floats(data, prefer_binary=prefer_binary)
            if vec is not None:
                self.vector.emit(vec)

class TcpClientSource(QtCore.QObject):
    vector = QtCore.pyqtSignal(np.ndarray)
    def __init__(self, spec: dict, parent=None):
        super().__init__(parent)
        from PyQt5.QtNetwork import QTcpSocket
        self.spec = spec
        self.socket = QTcpSocket(self)
        self.host = spec.get("host", "127.0.0.1")
        self.port = int(spec.get("port", 7000))
        self.format = spec.get("format", "float32_le_fixed")  # or ascii_line
        self.length = int(spec.get("length", 0))
        self.delim = spec.get("line_delimiter", "\n").encode("utf-8")
        self._buf = bytearray()
        self._recon = QtCore.QTimer(self); self._recon.setSingleShot(True)
        self._recon.timeout.connect(self._connect)
        self.socket.readyRead.connect(self._on_ready)
        try:
            self.socket.errorOccurred.connect(lambda *_: self._schedule_reconnect())
        except Exception:
            try: self.socket.error.connect(lambda *_: self._schedule_reconnect())
            except Exception: pass
        self.socket.disconnected.connect(self._schedule_reconnect)
        self._connect()
    def _connect(self):
        self._buf.clear(); self.socket.abort(); self.socket.connectToHost(self.host, self.port)
    def _schedule_reconnect(self):
        if not self._recon.isActive(): self._recon.start(500)
    @QtCore.pyqtSlot()
    def _on_ready(self):
        data = bytes(self.socket.readAll())
        if not data: return
        self._buf += data
        if self.format == "float32_le_fixed":
            if self.length <= 0: return
            frame_bytes = self.length * 4
            while len(self._buf) >= frame_bytes:
                chunk = self._buf[:frame_bytes]; del self._buf[:frame_bytes]
                vec = np.frombuffer(chunk, dtype="<f4").copy()
                self.vector.emit(vec)
        elif self.format == "ascii_line":
            while True:
                idx = self._buf.find(self.delim)
                if idx < 0: break
                line = self._buf[:idx]; del self._buf[:idx + len(self.delim)]
                s = line.decode("utf-8", "ignore").strip()
                if not s: continue
                parts = [p for p in s.replace(",", " ").split() if p]
                try: self.vector.emit(np.array([float(p) for p in parts], dtype=np.float32))
                except Exception: pass

class TcpServerSource(QtCore.QObject):
    vector = QtCore.pyqtSignal(np.ndarray)
    def __init__(self, spec: dict, parent=None):
        super().__init__(parent)
        from PyQt5.QtNetwork import QTcpServer
        self.spec = spec
        self.server = QTcpServer(self)
        ip = spec.get("bind_ip", "0.0.0.0")
        port = int(spec.get("port", 7000))
        addr = QHostAddress.AnyIPv4 if ip in ("0.0.0.0", "", None) else QHostAddress(ip)
        if not self.server.listen(addr, port):
            raise RuntimeError(f"Could not bind TCP {ip}:{port}")
        self.format = spec.get("format", "float32_le_fixed")
        self.length = int(spec.get("length", 0))
        self.delim = spec.get("line_delimiter", "\n").encode("utf-8")
        self.client = None; self._buf = bytearray()
        self.server.newConnection.connect(self._accept)
    def _accept(self):
        sock = self.server.nextPendingConnection()
        if self.client:
            try: self.client.readyRead.disconnect(); self.client.disconnected.disconnect()
            except Exception: pass
            self.client.close()
        self.client = sock
        self.client.readyRead.connect(self._on_ready)
        self.client.disconnected.connect(self._on_disc)
        self._buf.clear()
    def _on_disc(self): self.client = None; self._buf.clear()
    @QtCore.pyqtSlot()
    def _on_ready(self):
        if not self.client: return
        data = bytes(self.client.readAll())
        if not data: return
        self._buf += data
        if self.format == "float32_le_fixed":
            if self.length <= 0: return
            frame_bytes = self.length * 4
            while len(self._buf) >= frame_bytes:
                chunk = self._buf[:frame_bytes]; del self._buf[:frame_bytes]
                vec = np.frombuffer(chunk, dtype="<f4").copy()
                self.vector.emit(vec)
        elif self.format == "ascii_line":
            while True:
                idx = self._buf.find(self.delim)
                if idx < 0: break
                line = self._buf[:idx]; del self._buf[:idx + len(self.delim)]
                s = line.decode("utf-8", "ignore").strip()
                if not s: continue
                parts = [p for p in s.replace(",", " ").split() if p]
                try: self.vector.emit(np.array([float(p) for p in parts], dtype=np.float32))
                except Exception: pass
