from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSlider, QLabel, 
    QListWidget, QTableWidget, QTableWidgetItem, QAbstractItemView, QHeaderView, QInputDialog
)
from PySide6.QtCore import Qt, Signal

class PlaybackControls(QWidget):
    play_clicked = Signal()
    pause_clicked = Signal()
    stop_clicked = Signal()
    next_clicked = Signal()
    prev_clicked = Signal()
    seek_changed = Signal(int)
    volume_changed = Signal(int)

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Seek bar
        seek_layout = QHBoxLayout()
        self.time_label = QLabel("0:00")
        self.seek_slider = QSlider(Qt.Horizontal)
        self.duration_label = QLabel("0:00")
        
        self.seek_slider.sliderMoved.connect(self._on_seek_moved)
        
        seek_layout.addWidget(self.time_label)
        seek_layout.addWidget(self.seek_slider)
        seek_layout.addWidget(self.duration_label)
        
        # Buttons and Volume
        controls_layout = QHBoxLayout()
        
        # Standard unicode icons
        self.btn_prev = QPushButton("⏮")
        self.btn_play = QPushButton("▶")
        self.btn_pause = QPushButton("⏸")
        self.btn_stop = QPushButton("⏹")
        self.btn_next = QPushButton("⏭")
        
        self.btn_prev.clicked.connect(self.prev_clicked.emit)
        self.btn_play.clicked.connect(self.play_clicked.emit)
        self.btn_pause.clicked.connect(self.pause_clicked.emit)
        self.btn_stop.clicked.connect(self.stop_clicked.emit)
        self.btn_next.clicked.connect(self.next_clicked.emit)
        
        for btn in [self.btn_prev, self.btn_play, self.btn_pause, self.btn_stop, self.btn_next]:
            btn.setFixedSize(40, 40)
            controls_layout.addWidget(btn)
        
        controls_layout.addStretch()
        
        # Volume
        volume_label = QLabel("Vol:")
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(100)
        self.volume_slider.setFixedWidth(100)
        self.volume_slider.valueChanged.connect(self.volume_changed.emit)
        
        controls_layout.addWidget(volume_label)
        controls_layout.addWidget(self.volume_slider)
        
        layout.addLayout(seek_layout)
        layout.addLayout(controls_layout)
        
        # State tracking for smooth seeking
        self.is_dragging_seek = False
        self.seek_slider.sliderPressed.connect(self._seek_pressed)
        self.seek_slider.sliderReleased.connect(self._seek_released)
        
    def _seek_pressed(self):
        self.is_dragging_seek = True
        
    def _seek_released(self):
        self.is_dragging_seek = False
        self.seek_changed.emit(self.seek_slider.value())
        
    def _on_seek_moved(self, value):
        mins, secs = divmod(value, 60)
        self.time_label.setText(f"{mins}:{secs:02d}")

    def update_position(self, current_sec: int):
        if not self.is_dragging_seek:
            self.seek_slider.setValue(current_sec)
            mins, secs = divmod(current_sec, 60)
            self.time_label.setText(f"{mins}:{secs:02d}")
            
    def set_duration(self, total_sec: int):
        self.seek_slider.setRange(0, total_sec)
        mins, secs = divmod(total_sec, 60)
        self.duration_label.setText(f"{mins}:{secs:02d}")


class Sidebar(QWidget):
    playlist_selected = Signal(int)
    create_playlist_requested = Signal(str)
    
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.list_widget = QListWidget()
        self.list_widget.currentRowChanged.connect(self.playlist_selected.emit)
        
        self.btn_create = QPushButton("Create Playlist")
        self.btn_create.clicked.connect(self._request_create)
        
        layout.addWidget(self.list_widget)
        layout.addWidget(self.btn_create)
        
    def populate(self, playlists, active_index):
        self.list_widget.clear()
        for p in playlists:
            self.list_widget.addItem(p["name"])
        if 0 <= active_index < len(playlists):
            self.list_widget.setCurrentRow(active_index)
            
    def add_playlist(self, name: str):
        self.list_widget.addItem(name)
        
    def _request_create(self):
        text, ok = QInputDialog.getText(self, "New Playlist", "Playlist Name:")
        if ok and text.strip():
            self.create_playlist_requested.emit(text.strip())


class TrackList(QTableWidget):
    track_double_clicked = Signal(int)
    
    def __init__(self):
        super().__init__(0, 3)
        self.setHorizontalHeaderLabels(["Title", "Duration", "File Name"])
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        
        self.cellDoubleClicked.connect(self._on_double_click)
        
    def populate(self, tracks):
        self.setRowCount(0)
        self.setRowCount(len(tracks))
        for row, track in enumerate(tracks):
            title_item = QTableWidgetItem(track["title"])
            duration_item = QTableWidgetItem(self._format_duration(track["duration"]))
            duration_item.setTextAlignment(Qt.AlignCenter)
            file_item = QTableWidgetItem(track["path"].split('/')[-1])
            
            self.setItem(row, 0, title_item)
            self.setItem(row, 1, duration_item)
            self.setItem(row, 2, file_item)
            
    def set_playing_indicator(self, row: int):
        self.selectRow(row)

    def _on_double_click(self, row, col):
        self.track_double_clicked.emit(row)
        
    def _format_duration(self, duration: int) -> str:
        mins, secs = divmod(duration, 60)
        return f"{mins}:{secs:02d}"
