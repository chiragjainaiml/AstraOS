from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QPushButton,QListWidget,QListWidgetItem,QMessageBox
from app.modules.app_launcher.service import discover_shortcuts,launch_shortcut

class AppLauncherWidget(QWidget):
    def __init__(self,parent=None):
        super().__init__(parent);self.apps=[]
        root=QVBoxLayout(self);title=QLabel("Application Launcher");title.setStyleSheet("font-size:24px;font-weight:700;");root.addWidget(title)
        row=QHBoxLayout();self.search=QLineEdit();self.search.setPlaceholderText("Search applications");refresh=QPushButton("Refresh apps");row.addWidget(self.search);row.addWidget(refresh);root.addLayout(row)
        self.items=QListWidget();root.addWidget(self.items);launch=QPushButton("Launch selected app");root.addWidget(launch);self.status=QLabel();root.addWidget(self.status)
        self.search.textChanged.connect(self.populate);refresh.clicked.connect(self.refresh_apps);launch.clicked.connect(self.launch_selected);self.items.itemDoubleClicked.connect(lambda _:self.launch_selected())
        self.setStyleSheet("QWidget{color:#e9eefb} QLineEdit,QListWidget{background:#182235;border:1px solid #34435d;padding:7px} QPushButton{background:#5865f2;color:white;border:0;border-radius:7px;padding:9px}")
        self.refresh_apps()
    def refresh_apps(self):
        try:self.apps=discover_shortcuts();self.populate();self.status.setText(f"{len(self.apps)} shortcuts discovered")
        except Exception as e:QMessageBox.warning(self,"App Launcher",str(e))
    def populate(self):
        q=self.search.text().casefold();self.items.clear()
        for app in self.apps:
            if not q or q in app["name"].casefold():
                item=QListWidgetItem(app["name"]);item.setData(256,app["path"]);self.items.addItem(item)
    def launch_selected(self):
        item=self.items.currentItem()
        if item is None:QMessageBox.information(self,"Select app","Select an application first.");return
        try:
            launch_shortcut(item.data(256),[a["path"] for a in self.apps]);self.status.setText("Launch requested: "+item.text())
        except Exception as e:QMessageBox.warning(self,"Launch blocked",str(e))
