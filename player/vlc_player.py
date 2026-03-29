import sys
import vlc
from PySide6.QtCore import QObject, Signal, QTimer

class PlayerController(QObject):
    # Signals to communicate to the UI
    track_finished = Signal()
    position_changed = Signal(int)  # in seconds
    
    def __init__(self):
        super().__init__()
        self.instance = vlc.Instance("--no-xlib")
        self.player = self.instance.media_player_new()
        
        # Timer to poll for position updates
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_position)
        
        # Hook up events
        self.events = self.player.event_manager()
        self.events.event_attach(vlc.EventType.MediaPlayerEndReached, self._on_end_reached)

    def load_track(self, path: str):
        media = self.instance.media_new(path)
        self.player.set_media(media)

    def play(self):
        self.player.play()
        self.timer.start(500) # update every 500ms

    def pause(self):
        self.player.pause()

    def stop(self):
        self.player.stop()
        self.timer.stop()
        self.position_changed.emit(0)

    def seek(self, position_seconds: int):
        # VLC seek is in ms
        self.player.set_time(position_seconds * 1000)

    def set_volume(self, level: int):
        self.player.audio_set_volume(level)

    def get_volume(self) -> int:
        return self.player.audio_get_volume()

    def is_playing(self) -> bool:
        return self.player.is_playing() == 1

    def _update_position(self):
        if self.player.is_playing():
            time_ms = self.player.get_time()
            if time_ms >= 0:
                self.position_changed.emit(time_ms // 1000)

    @vlc.callbackmethod
    def _on_end_reached(self, event):
        # This callback happens in a VLC thread! 
        # Emitting a Qt signal makes it safe to handle on the main GUI thread.
        self.track_finished.emit()
