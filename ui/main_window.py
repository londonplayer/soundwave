from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QSplitter, QFileDialog, QMessageBox, QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from ui.components import Sidebar, TrackList, PlaybackControls
from player.vlc_player import PlayerController
from models.playlist import PlaylistManager
from services.storage import StorageService
from services.file_scanner import FileScanner
from services.metadata_extractor import MetadataExtractor

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Soundwave")
        self.resize(900, 600)
        
        # Services & Models
        self.storage = StorageService()
        self.playlist_manager = PlaylistManager()
        self.player = PlayerController()
        
        self.current_playing_row = -1
        
        # Setup UI
        self._setup_ui()
        self._setup_shortcuts()
        self._connect_signals()
        
        # Load State
        self._load_state()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Splitter for sidebar and track list
        splitter = QSplitter(Qt.Horizontal)
        
        self.sidebar = Sidebar()
        self.track_list = TrackList()
        
        splitter.addWidget(self.sidebar)
        splitter.addWidget(self.track_list)
        splitter.setSizes([200, 700])
        
        # Playback controls at bottom
        self.controls = PlaybackControls()
        
        main_layout.addWidget(splitter, 1) # stretch factor 1
        main_layout.addWidget(self.controls)
        
        # Menu bar
        menu = self.menuBar()
        file_menu = menu.addMenu("File")
        
        action_add_folder = file_menu.addAction("Add Folder to Current Playlist")
        action_add_folder.triggered.connect(self._add_folder)

    def _setup_shortcuts(self):
        # Space -> Play/Pause
        QShortcut(QKeySequence(Qt.Key_Space), self).activated.connect(self._toggle_playback)
        # Left -> Prev
        QShortcut(QKeySequence(Qt.Key_Left), self).activated.connect(self._prev_track)
        # Right -> Next
        QShortcut(QKeySequence(Qt.Key_Right), self).activated.connect(self._next_track)

    def _connect_signals(self):
        # Sidebar
        self.sidebar.playlist_selected.connect(self._on_playlist_selected)
        self.sidebar.create_playlist_requested.connect(self._create_playlist)
        
        # Track List
        self.track_list.track_double_clicked.connect(self._play_track_at)
        
        # Controls
        self.controls.play_clicked.connect(self._play_current)
        self.controls.pause_clicked.connect(self.player.pause)
        self.controls.stop_clicked.connect(self.player.stop)
        self.controls.next_clicked.connect(self._next_track)
        self.controls.prev_clicked.connect(self._prev_track)
        self.controls.seek_changed.connect(self.player.seek)
        self.controls.volume_changed.connect(self.player.set_volume)
        
        # Player
        self.player.position_changed.connect(self.controls.update_position)
        self.player.track_finished.connect(self._on_track_finished)

    def _load_state(self):
        state = self.storage.load_state()
        if "playlists" in state:
            self.playlist_manager.load_from_dict(state["playlists"])
            
        self.playlist_manager.current_playlist_index = state.get("last_playlist_index", -1)
        self.sidebar.populate(self.playlist_manager.to_list(), self.playlist_manager.current_playlist_index)
        
        vol = state.get("last_volume", 100)
        self.controls.volume_slider.setValue(vol)
        self.player.set_volume(vol)
        
        if self.playlist_manager.current_playlist_index >= 0:
            self._refresh_track_list()
            
    def _save_state(self):
        self.storage.save_state(
            self.playlist_manager,
            self.playlist_manager.current_playlist_index,
            self.current_playing_row,
            self.controls.volume_slider.value()
        )

    def closeEvent(self, event):
        self.player.stop()
        self._save_state()
        super().closeEvent(event)

    def _create_playlist(self, name: str):
        self.playlist_manager.add_playlist(name)
        self.sidebar.add_playlist(name)
        
    def _on_playlist_selected(self, index: int):
        self.playlist_manager.current_playlist_index = index
        self._refresh_track_list()
        
    def _refresh_track_list(self):
        playlist = self.playlist_manager.get_current_playlist()
        if playlist:
            self.track_list.populate(playlist.to_dict()["tracks"])
        else:
            self.track_list.populate([])

    def _add_folder(self):
        playlist = self.playlist_manager.get_current_playlist()
        if not playlist:
            QMessageBox.warning(self, "No Playlist", "Please create or select a playlist first.")
            return
            
        folder = QFileDialog.getExistingDirectory(self, "Select Folder with MP3s")
        if not folder:
            return
            
        QApplication.setOverrideCursor(Qt.WaitCursor)
        self.statusBar().showMessage("Scanning files...")
        QApplication.processEvents()
        
        files = FileScanner.scan_directory(folder)
        for f in files:
            track = MetadataExtractor.get_track_info(f)
            playlist.add_track(track)
            
        self._refresh_track_list()
        QApplication.restoreOverrideCursor()
        self.statusBar().showMessage(f"Added {len(files)} files to playlist.", 2000)
        self._save_state() # auto-save playlist when modifying
        
    def _play_track_at(self, row: int):
        playlist = self.playlist_manager.get_current_playlist()
        if not playlist or not playlist.tracks:
            return
            
        if 0 <= row < len(playlist.tracks):
            track = playlist.tracks[row]
            self.current_playing_row = row 
            self.track_list.set_playing_indicator(row)
            self.controls.set_duration(track.duration)
            self.player.load_track(track.path)
            self.player.play()

    def _play_current(self):
        if not self.player.is_playing() and self.current_playing_row == -1:
            self._play_track_at(0)
        else:
            self.player.play()

    def _toggle_playback(self):
        if self.player.is_playing():
            self.player.pause()
        else:
            self._play_current()

    def _next_track(self):
        playlist = self.playlist_manager.get_current_playlist()
        if not playlist: return
        next_row = self.current_playing_row + 1
        if next_row < len(playlist.tracks):
            self._play_track_at(next_row)
        else:
            self.player.stop()

    def _prev_track(self):
        playlist = self.playlist_manager.get_current_playlist()
        if not playlist: return
        prev_row = self.current_playing_row - 1
        if prev_row >= 0:
            self._play_track_at(prev_row)

    def _on_track_finished(self):
        self._next_track()
