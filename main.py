import sys

from PySide6.QtWidgets import QApplication
from app.ui.main_window import AstraOSWindow
from app.core.logger import get_logger


def main():
    logger = get_logger()
    app = QApplication(sys.argv)
    app.setApplicationName("AstraOS")
    app.setOrganizationName("AstraOS")

    window = AstraOSWindow()
    window.show()

    logger.info("AstraOS desktop application started")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
