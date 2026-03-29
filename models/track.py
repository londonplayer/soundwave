from dataclasses import dataclass
import os

@dataclass
class Track:
    path: str
    title: str = ""
    duration: int = 0  # in seconds
    index: int = -1
    
    @property
    def filename(self) -> str:
        return os.path.basename(self.path)

    @property
    def formatted_duration(self) -> str:
        mins, secs = divmod(self.duration, 60)
        return f"{mins}:{secs:02d}"
