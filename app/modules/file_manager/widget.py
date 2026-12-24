from pathlib import Path
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QPushButton,QTableWidget,QTableWidgetItem,QHeaderView,QFileDialog,QMessageBox,QInputDialog
from app.modules.file_manager.service import list_directory,search_files,find_duplicates,preview_move,move_item,rename_item

class FileManagerWidget(QWidget):
    def __init__(self,parent=None):
        super().__init__(parent); self.folder=str(Path.home())
        root=QVBoxLayout(self); title=QLabel("Smart File Manager"); title.setStyleSheet("font-size:24px;font-weight:700;"); root.addWidget(title)
        row=QHBoxLayout(); self.path=QLineEdit(self.folder); browse=QPushButton("Browse"); openb=QPushButton("Open"); up=QPushButton("Up")
        for w in (self.path,browse,openb,up): row.addWidget(w)
        root.addLayout(row)
        row2=QHBoxLayout(); self.query=QLineEdit(); self.query.setPlaceholderText("Search files..."); search=QPushButton("Search"); dup=QPushButton("Find duplicates"); refresh=QPushButton("Refresh")
        for w in (self.query,search,dup,refresh): row2.addWidget(w)
        root.addLayout(row2)
        self.table=QTableWidget(0,4); self.table.setHorizontalHeaderLabels(["Name","Type","Size","Path"]); self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.Stretch); self.table.horizontalHeader().setSectionResizeMode(3,QHeaderView.Stretch); self.table.setSelectionBehavior(QTableWidget.SelectRows); self.table.setEditTriggers(QTableWidget.NoEditTriggers); root.addWidget(self.table)
        actions=QHBoxLayout(); rename=QPushButton("Rename"); move=QPushButton("Move")
        actions.addWidget(rename); actions.addWidget(move); root.addLayout(actions)
        self.status=QLabel("Ready"); root.addWidget(self.status)
        browse.clicked.connect(self.browse); openb.clicked.connect(lambda:self.load(self.path.text())); up.clicked.connect(lambda:self.load(str(Path(self.folder).parent))); refresh.clicked.connect(lambda:self.load(self.folder)); search.clicked.connect(self.search_files); self.query.returnPressed.connect(self.search_files); dup.clicked.connect(self.duplicates); rename.clicked.connect(self.rename_item); move.clicked.connect(self.move_item)
        self.setStyleSheet("QWidget{color:#e9eefb} QLineEdit,QTableWidget{background:#182235;border:1px solid #34435d;padding:6px} QPushButton{background:#5865f2;color:white;border:0;border-radius:7px;padding:9px}")
        self.load(self.folder)
    def error(self,e): QMessageBox.warning(self,"File Manager",str(e))
    def browse(self):
        p=QFileDialog.getExistingDirectory(self,"Choose folder",self.folder)
        if p:self.load(p)
    def load(self,folder):
        try:
            entries=list_directory(folder); self.folder=str(Path(folder).resolve()); self.path.setText(self.folder); self.fill([(x["name"],x["type"],x["size"],x["path"]) for x in entries]); self.status.setText(f"{len(entries)} items")
        except Exception as e:self.error(e)
    def fill(self,rows):
        self.table.setRowCount(len(rows))
        for r,row in enumerate(rows):
            for c,v in enumerate(row):self.table.setItem(r,c,QTableWidgetItem(str(v)))
    def selected(self):
        r=self.table.currentRow()
        if r<0 or not self.table.item(r,3): QMessageBox.information(self,"Select item","Select a file or folder first."); return None
        return self.table.item(r,3).text()
    def search_files(self):
        q=self.query.text().strip()
        if not q:self.load(self.folder);return
        try:
            paths=search_files(self.folder,q); rows=[]
            for x in paths:
                p=Path(x)
                try:s=p.stat().st_size if p.is_file() else 0
                except OSError:s=0
                rows.append((p.name,"Folder" if p.is_dir() else "File",s,str(p)))
            self.fill(rows);self.status.setText(f"{len(rows)} results")
        except Exception as e:self.error(e)
    def duplicates(self):
        try:
            groups=find_duplicates(self.folder)
            msg="No duplicate files found." if not groups else "\\n\\n".join("\\n".join(g) for g in groups)
            QMessageBox.information(self,"Duplicate scan",msg);self.status.setText(f"{len(groups)} duplicate groups; nothing deleted")
        except Exception as e:self.error(e)
    def rename_item(self):
        src=self.selected()
        if not src:return
        name,ok=QInputDialog.getText(self,"Rename","New name:",text=Path(src).name)
        if not ok or not name.strip():return
        try:
            plan=rename_item(src,name.strip(),False)
            if QMessageBox.question(self,"Confirm rename",f"Rename to {plan['destination']}?")==QMessageBox.Yes:rename_item(src,name.strip(),True);self.load(self.folder)
        except Exception as e:self.error(e)
    def move_item(self):
        src=self.selected()
        if not src:return
        folder=QFileDialog.getExistingDirectory(self,"Destination folder",self.folder)
        if not folder:return
        dest=str(Path(folder)/Path(src).name)
        try:
            plan=preview_move(src,dest)
            if QMessageBox.question(self,"Confirm move",f"Move to {plan['destination']}?")==QMessageBox.Yes:move_item(src,dest,True);self.load(self.folder)
        except Exception as e:self.error(e)
