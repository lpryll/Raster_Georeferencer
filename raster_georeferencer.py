from qgis.PyQt.QtWidgets import QAction
from qgis.PyQt.QtGui import QIcon
import os

from . import qt_compat as C


class RasterGeoreferencerPlugin:
    """Main plugin class registered with QGIS: adds the toolbar/menu
    icon and opens the georeferencing dialog when clicked."""

    MENU_NAME = "Raster Georeferencer"

    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dialog = None
        self.plugin_dir = os.path.dirname(__file__)

    def initGui(self):
        icon_path = os.path.join(self.plugin_dir, "icon.png")
        icon = QIcon(icon_path)
        self.action = QAction(icon, "Raster Georeferencer (GCP)", self.iface.mainWindow())
        self.action.setWhatsThis("Georeferences a raster using control points.")
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToRasterMenu(self.MENU_NAME, self.action)

    def unload(self):
        if self.dialog is not None:
            try:
                self.dialog.cancel_map_pick()
                self.dialog.close()
            except RuntimeError:
                pass  # already deleted
            self.dialog = None
        if self.action is not None:
            self.iface.removePluginRasterMenu(self.MENU_NAME, self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action = None

    def run(self):
        # The dialog is non-modal (the main map stays usable for "Pick
        # Coordinates from Map"), so re-use an open one instead of stacking
        # a second window.
        if self.dialog is not None:
            try:
                if self.dialog.picking:
                    # waiting for a map click with the dialog hidden: bring it back
                    self.dialog.cancel_map_pick()
                    return
                if self.dialog.isVisible():
                    self.dialog.raise_()
                    self.dialog.activateWindow()
                    return
            except RuntimeError:
                # closed dialogs are deleted on the C++ side; create a new one
                self.dialog = None

        from .georeferencer_dialog import GeoreferencerDialog
        self.dialog = GeoreferencerDialog(self.iface.mainWindow(), iface=self.iface)
        self.dialog.setAttribute(C.WA_DELETE_ON_CLOSE, True)
        self.dialog.show()
