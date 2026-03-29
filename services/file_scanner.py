import os
from typing import List

class FileScanner:
    @staticmethod
    def scan_directory(directory: str) -> List[str]:
        mp3_files = []
        for root, _, files in os.walk(directory):
            for file in files:
                if file.lower().endswith('.mp3'):
                    mp3_files.append(os.path.join(root, file))
        return mp3_files
