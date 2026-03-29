from typing import List, Optional
from models.track import Track

class Playlist:
    def __init__(self, name: str, tracks: Optional[List[Track]] = None):
        self.name = name
        self.tracks: List[Track] = tracks or []
        
    def add_track(self, track: Track):
        if track not in self.tracks:
            self.tracks.append(track)
            
    def remove_track(self, index: int):
        if 0 <= index < len(self.tracks):
            self.tracks.pop(index)

    def clear(self):
        self.tracks.clear()
        
    def to_dict(self):
        return {
            "name": self.name,
            "tracks": [{"path": t.path, "title": t.title, "duration": t.duration} for t in self.tracks]
        }
        
    @classmethod
    def from_dict(cls, data: dict):
        tracks = [Track(path=t["path"], title=t.get("title", ""), duration=t.get("duration", 0)) for t in data.get("tracks", [])]
        return cls(name=data["name"], tracks=tracks)


class PlaylistManager:
    def __init__(self):
        self.playlists: List[Playlist] = []
        self.current_playlist_index: int = -1
        
    def add_playlist(self, name: str) -> Playlist:
        for p in self.playlists:
            if p.name == name:
                return p
        new_playlist = Playlist(name)
        self.playlists.append(new_playlist)
        return new_playlist
        
    def remove_playlist(self, index: int):
        if 0 <= index < len(self.playlists):
            self.playlists.pop(index)
            if self.current_playlist_index == index:
                self.current_playlist_index = -1
            elif self.current_playlist_index > index:
                self.current_playlist_index -= 1
                
    def get_current_playlist(self) -> Optional[Playlist]:
        if 0 <= self.current_playlist_index < len(self.playlists):
            return self.playlists[self.current_playlist_index]
        return None
        
    def load_from_dict(self, data: list):
        self.playlists = [Playlist.from_dict(p) for p in data]
        
    def to_list(self) -> list:
        return [p.to_dict() for p in self.playlists]
