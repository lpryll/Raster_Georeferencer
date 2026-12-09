from qgis.PyQt.QtCore import QPointF, QRectF
from qgis.PyQt.QtGui import QBrush, QColor, QFont, QPainterPath, QPen
from qgis.core import QgsPointXY
from qgis.gui import QgsMapCanvasItem

from . import qt_compat as C


class GcpMapMarker(QgsMapCanvasItem):
    """Numbered crosshair shown on the main QGIS map canvas at the location
    of a control point, so already-entered points stay visible while the
    next ones are picked.

    `point` is in the map canvas CRS. Like QgsVertexMarker, the item follows
    the canvas on pan/zoom through updatePosition().
    """

    RADIUS = 6
    ARM = 11
    RED = QColor(222, 40, 40)
    HALO = QColor(255, 255, 255)

    def __init__(self, canvas, point, label):
        super().__init__(canvas)
        self._point = QgsPointXY(point)
        self._label = str(label)
        self._font = QFont()
        self._font.setBold(True)
        self._font.setPointSize(9)
        self.setZValue(1000)  # above layers and rubber bands
        self.updatePosition()

    def point(self):
        return QgsPointXY(self._point)

    def label(self):
        return self._label

    def boundingRect(self):
        pad = self.ARM + 3
        text_width = 10 * len(self._label) + 8
        return QRectF(-pad, -(self.ARM + 10), 2 * pad + text_width, 2 * pad + 7)

    def updatePosition(self):
        self.setPos(self.toCanvasCoordinates(self._point))
        self.update()

    # QgsMapCanvasItem exposes both paint(QPainter) and the QGraphicsItem
    # 3-argument form, so accept both call styles.
    def paint(self, painter, option=None, widget=None):
        painter.setRenderHint(C.RENDER_ANTIALIAS, True)
        origin = QPointF(0, 0)
        arm = self.ARM

        label_path = QPainterPath()
        label_path.addText(QPointF(self.RADIUS + 3, -(self.RADIUS + 2)), self._font, self._label)

        # white halo first so the marker reads on dark and light backgrounds
        for color, width in ((self.HALO, 4), (self.RED, 2)):
            painter.setPen(QPen(color, width))
            painter.drawEllipse(origin, self.RADIUS, self.RADIUS)
            painter.drawLine(QPointF(-arm, 0), QPointF(arm, 0))
            painter.drawLine(QPointF(0, -arm), QPointF(0, arm))
            if color is self.HALO:
                painter.drawPath(label_path)
        painter.fillPath(label_path, QBrush(self.RED))
