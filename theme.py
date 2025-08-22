from PyQt5 import QtWidgets, QtGui
import pyqtgraph as pg

def apply_theme_from_cfg(cfg, panels: dict):
    theme = cfg.app.get("theme", {}) or {}
    apply_theme(theme, panels)

def apply_theme(theme: dict, panels: dict):
    app = QtWidgets.QApplication.instance()
    name = (theme.get("name") or "fusion-dark").lower()  # default: dark

    if name.startswith("fusion"):
        app.setStyle("Fusion")
        pal = QtGui.QPalette()
        if name == "fusion-dark":
            bg = QtGui.QColor(53, 53, 53)
            base = QtGui.QColor(42, 42, 42)
            text = QtGui.QColor(220, 220, 220)
            pal.setColor(QtGui.QPalette.Window, bg)
            pal.setColor(QtGui.QPalette.Base, base)
            pal.setColor(QtGui.QPalette.AlternateBase, bg)
            pal.setColor(QtGui.QPalette.ToolTipBase, text)
            pal.setColor(QtGui.QPalette.ToolTipText, text)
            pal.setColor(QtGui.QPalette.Text, text)
            pal.setColor(QtGui.QPalette.Button, bg)
            pal.setColor(QtGui.QPalette.ButtonText, text)
            pal.setColor(QtGui.QPalette.Highlight, QtGui.QColor(100, 100, 255))
            pal.setColor(QtGui.QPalette.HighlightedText, QtGui.QColor(0, 0, 0))
        else:
            bg = QtGui.QColor("#f2f2f2")
            base = QtGui.QColor("#ffffff")
            text = QtGui.QColor("#222222")
            pal.setColor(QtGui.QPalette.Window, bg)
            pal.setColor(QtGui.QPalette.Base, base)
            pal.setColor(QtGui.QPalette.AlternateBase, QtGui.QColor("#e9e9e9"))
            pal.setColor(QtGui.QPalette.ToolTipBase, base)
            pal.setColor(QtGui.QPalette.ToolTipText, text)
            pal.setColor(QtGui.QPalette.Text, text)
            pal.setColor(QtGui.QPalette.Button, QtGui.QColor("#e6e6e6"))
            pal.setColor(QtGui.QPalette.ButtonText, text)
            pal.setColor(QtGui.QPalette.Highlight, QtGui.QColor("#4c7bd9"))
            pal.setColor(QtGui.QPalette.HighlightedText, QtGui.QColor("#ffffff"))
        app.setPalette(pal)
    elif name == "native":
        app.setStyle(app.style().objectName())
        app.setPalette(app.style().standardPalette())

    pg_bg = theme.get("pg_background", "#0f0f12")
    pg_fg = theme.get("pg_foreground", "#e6e6e6")
    pg.setConfigOption("background", pg_bg)
    pg.setConfigOption("foreground", pg_fg)

    # Update existing plots
    if isinstance(panels, dict):
        for w in panels.values():
            try:
                w.setBackground(pg_bg)
                w.plotItem.getAxis("left").setTextPen(pg_fg)
                w.plotItem.getAxis("bottom").setTextPen(pg_fg)
                w.plotItem.getAxis("left").setPen(pg_fg)
                w.plotItem.getAxis("bottom").setPen(pg_fg)
            except Exception:
                pass

def add_theme_menu(window, cfg, panels_dict):
    m_view = window.menuBar().addMenu("View")
    m_theme = m_view.addMenu("Theme")
    def set_theme(name, pg_bg, pg_fg):
        cfg.app.setdefault("theme", {})
        cfg.app["theme"]["name"] = name
        cfg.app["theme"]["pg_background"] = pg_bg
        cfg.app["theme"]["pg_foreground"] = pg_fg
        apply_theme(cfg.app["theme"], panels_dict)
    act1 = m_theme.addAction("Light UI + Dark Plots")
    act1.triggered.connect(lambda: set_theme("fusion-light", "#0f0f12", "#e6e6e6"))
    act2 = m_theme.addAction("Dark UI + Dark Plots")
    act2.triggered.connect(lambda: set_theme("fusion-dark", "#0f0f12", "#e6e6e6"))
    act3 = m_theme.addAction("Light UI + Light Plots")
    act3.triggered.connect(lambda: set_theme("fusion-light", "#ffffff", "#222222"))
