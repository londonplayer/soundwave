from mutagen.mp3 import MP3
import os
from models.track import Track

class MetadataExtractor:
    @staticmethod
    def get_track_info(filepath: str) -> Track:
        title = os.path.splitext(os.path.basename(filepath))[0]
        duration = 0
        try:
            audio = MP3(filepath)
            duration = int(audio.info.length)
            
            # Try to get title from ID3 tags
            if audio.tags and 'TIT2' in audio.tags:
                tag_title = str(audio.tags['TIT2'])
                if tag_title:
                    title = tag_title
        except Exception:
            # Fallback to defaults if there's any file reading/mutagen parsing error
            pass
            
        return Track(path=filepath, title=title, duration=duration)
