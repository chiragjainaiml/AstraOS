import psutil
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QLabel, QProgressBar, QPushButton

class SystemMonitorWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        title = QLabel("System Monitor")
        title.setStyleSheet("font-size:24px;font-weight:700;")
        layout.addWidget(title)
        grid = QGridLayout(); layout.addLayout(grid)
        self.metrics = {}
        for i, key in enumerate(("CPU", "Memory", "Disk", "Battery")):
            card = QWidget(); card.setStyleSheet("background:#182235;border:1px solid #34435d;border-radius:12px;padding:12px;")
            card_layout = QVBoxLayout(card)
            name = QLabel(key); value = QLabel("Loading...")
            value.setStyleSheet("font-size:20px;font-weight:700;color:#91a4ff;")
            bar = QProgressBar(); bar.setRange(0,100)
            card_layout.addWidget(name); card_layout.addWidget(value); card_layout.addWidget(bar)
            grid.addWidget(card, i//2, i%2)
            self.metrics[key] = (value, bar)
        self.refresh_button = QPushButton("Refresh now")
        layout.addWidget(self.refresh_button)
        self.refresh_button.clicked.connect(self.refresh)
        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(2000)
        self.setStyleSheet("QWidget{color:#e9eefb;} QPushButton{background:#5865f2;color:white;border:0;border-radius:8px;padding:10px;}")
        self.refresh()

    def refresh(self):
        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory().percent
        disk = psutil.disk_usage(str(__import__("pathlib").Path.home().anchor)).percent
        battery = psutil.sensors_battery()
        values = {"CPU": (cpu, f"{cpu:.0f}%"), "Memory": (mem, f"{mem:.0f}% used"),
                  "Disk": (disk, f"{disk:.0f}% used")}
        if battery is None:
            values["Battery"] = (0, "Not available")
        else:
            values["Battery"] = (battery.percent, f"{battery.percent:.0f}%")
        for key, (number, label) in values.items():
            value, bar = self.metrics[key]
            value.setText(label); bar.setValue(int(number))
            bar.setVisible(key != "Battery" or battery is not None)
