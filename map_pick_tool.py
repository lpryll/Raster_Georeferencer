from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtGui import QCursor
from qgis.gui import QgsMapTool

from . import qt_compat as C


class MapPickTool(QgsMapTool):
    """Map tool for the main QGIS canvas that reports a single click.

    Left click   -> `picked(QgsPointXY)` in the canvas CRS. If the project's
                    snapping is enabled, the snapped location is reported.
    Right click or Esc -> `cancelled()`.
    """

    picked = pyqtSignal(object)
    cancelled = pyqtSignal()

    def __init__(self, canvas):
        super().__init__(canvas)
        self.setCursor(QCursor(C.CURSOR_CROSS))

    def canvasReleaseEvent(self, event):
        if event.button() == C.MOUSE_LEFT:
            # snapPoint() falls back to the plain map point when snapping is off
            self.picked.emit(event.snapPoint())
        elif event.button() == C.MOUSE_RIGHT:
            self.cancelled.emit()

    def keyPressEvent(self, event):
        if event.key() == C.KEY_ESCAPE:
            event.accept()
            self.cancelled.emit()
        else:
            super().keyPressEvent(event)
