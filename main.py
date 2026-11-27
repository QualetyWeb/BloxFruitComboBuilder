from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import QObject, QTimer, Slot
from PySide6.QtGui import QIcon

from bloxcombo.catalog import CatalogClient
from bloxcombo.paths import bundle_root, data_folder_is_fallback, ensure_user_data, user_data_dir
from bloxcombo.version import __version__
from bloxcombo.window import CatalogWorker, MainWindow, StartupWindow


class ApplicationController(QObject):
    """Routes worker results to widgets on the GUI thread."""

    def __init__(self, startup: StartupWindow, window: MainWindow, worker: CatalogWorker) -> None:
        super().__init__()
        self.startup = startup
        self.window = window
        self.worker = worker
        worker.progress.connect(startup.update_progress)
        worker.finished_catalog.connect(self.show_main)

    @Slot(object, bool, str)
    def show_main(self, items, online: bool, message: str) -> None:
        self.window.set_catalog(items)
        if data_folder_is_fallback():
            note = f"Using backup data folder: {user_data_dir()}"
            message = f"{message} · {note}" if message else note
        self.window.set_connection_state(online, message)
        self.startup.close()
        self.window.show()


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Blox Fruits Combo Creator")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("Combo Creator")
    app.setStyle("Fusion")
    app.setFont(app.font())
    icon_path = bundle_root() / "assets" / "app.png"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))

    app.setStyleSheet("""
        QWidget { font-family: 'Segoe UI', 'Inter', sans-serif; }
        QToolTip { color: #f3f4f6; background: #17191e; border: 1px solid #3a3e47;
                   padding: 7px 9px; border-radius: 7px; }
    """)

    # Create BloxFruitsComboBuilder next to the exe and seed it before any download.
    try:
        ensure_user_data()
    except OSError as error:
        QMessageBox.critical(
            None,
            "Blox Fruits Combo Creator",
            f"Could not create the data folder.\n\n{error}\n\n"
            "Check that the app folder is writable, then start the app again.",
        )
        return 1

    client = CatalogClient()
    local_items = client.load_local_catalog()
    startup = StartupWindow(local_items)
    window = MainWindow(local_items)
    worker = CatalogWorker(client)
    controller = ApplicationController(startup, window, worker)
    startup.show()
    QTimer.singleShot(80, worker.start)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
