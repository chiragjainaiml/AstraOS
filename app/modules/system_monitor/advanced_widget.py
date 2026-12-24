from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView
from app.modules.system_monitor.advanced_service import get_system_snapshot, get_top_processes

def _speed(value):
    value = float(value)
    for unit in ("B/s", "KB/s", "MB/s", "GB/s"):
        if value < 1024 or unit == "GB/s":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GB/s"

def _uptime(seconds):
    days, rem = divmod(int(seconds), 86400)
    hours, rem = divmod(rem, 3600)
    return f"{days}d {hours}h {rem//60}m"

class AdvancedSystemMonitorWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.metrics = {}
        root = QVBoxLayout(self)
        title = QLabel("Advanced System Monitor")
        title.setStyleSheet("font-size:25px;font-weight:700;")
        root.addWidget(title)
        subtitle = QLabel("Live hardware, network and process overview")
        subtitle.setObjectName("muted")
        root.addWidget(subtitle)
        grid = QGridLayout()
        root.addLayout(grid)
        for i, key in enumerate(("CPU", "Memory", "Disk", "Battery")):
            card = QWidget()
            card.setObjectName("card")
            box = QVBoxLayout(card)
            name = QLabel(key.upper()); name.setObjectName("muted")
            value = QLabel("Loading...")
            value.setStyleSheet("font-size:20px;font-weight:700;")
            bar = QProgressBar(); bar.setRange(0, 100); bar.setTextVisible(False)
            box.addWidget(name); box.addWidget(value); box.addWidget(bar)
            grid.addWidget(card, i//2, i%2)
            self.metrics[key] = (value, bar)
        self.details = QLabel("Network and uptime loading...")
        self.details.setWordWrap(True)
        root.addWidget(self.details)
        root.addWidget(QLabel("Top processes by memory"))
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["PID", "Process", "Memory"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setMaximumHeight(230)
        root.addWidget(self.table)
        controls = QHBoxLayout()
        self.status = QLabel("Refreshing every 2 seconds")
        refresh = QPushButton("Refresh now")
        refresh.clicked.connect(self.refresh)
        controls.addWidget(self.status); controls.addStretch(); controls.addWidget(refresh)
        root.addLayout(controls)
        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(2000)
        self.refresh()

    def refresh(self):
        try:
            d = get_system_snapshot()
            values = {
                "CPU": (d["cpu_percent"], f'{d["cpu_percent"]:.0f}% · {d["cpu_cores"]} logical cores'),
                "Memory": (d["memory_percent"], f'{d["memory_used_gb"]:.1f} / {d["memory_total_gb"]:.1f} GB'),
                "Disk": (d["disk_percent"], f'{d["disk_used_gb"]:.1f} / {d["disk_total_gb"]:.1f} GB'),
                "Battery": (d["battery_percent"] or 0, "Not available" if d["battery_percent"] is None else f'{d["battery_percent"]:.0f}%'),
            }
            for key, (number, label) in values.items():
                value, bar = self.metrics[key]
                value.setText(label); bar.setValue(max(0, min(100, int(number))))
                bar.setVisible(key != "Battery" or d["battery_percent"] is not None)
            plug = " · Plugged in" if d["battery_plugged"] else (" · On battery" if d["battery_plugged"] is False else "")
            self.details.setText(f'Network ↓ {_speed(d["download_bytes_per_sec"])}  ↑ {_speed(d["upload_bytes_per_sec"])}  |  Uptime: {_uptime(d["uptime_seconds"])}{plug}')
            rows = get_top_processes(8)
            self.table.setRowCount(len(rows))
            for i, proc in enumerate(rows):
                self.table.setItem(i, 0, QTableWidgetItem(str(proc["pid"])))
                self.table.setItem(i, 1, QTableWidgetItem(proc["name"]))
                self.table.setItem(i, 2, QTableWidgetItem(f'{proc["memory_percent"]:.2f}%'))
            self.status.setText("Live data updated")
        except Exception as exc:
            self.status.setText(f"Refresh error: {exc}")
