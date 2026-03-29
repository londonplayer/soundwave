import json
import os
from models.playlist import PlaylistManager

class StorageService:
    def __init__(self, filepath="soundwave_data.json"):
        self.filepath = filepath

    def save_state(self, playlist_manager: PlaylistManager, last_playlist_index: int, last_track_index: int, last_volume: int):
        data = {
            "playlists": playlist_manager.to_list(),
            "last_playlist_index": last_playlist_index,
            "last_track_index": last_track_index,
            "last_volume": last_volume,
        }
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving state: {e}")

    def load_state(self) -> dict:
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading state: {e}")
        return {}
