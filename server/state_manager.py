# server/state_manager.py
import json
import os
from typing import Dict, Any

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def default_state() -> Dict[str, Any]:
    return {
        "script_done": False,
        "script_path": None,
        "images_done": [],   # list of ints (1-based scene indexes)
        "images_paths": {},  # map idx -> path
        "audio_done": [],    # list of ints
        "audio_paths": {},   # map idx -> path
        "video_done": False,
        "video_path": None
    }

class StateManager:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        ensure_dir(self.base_dir)
        self.state_file = os.path.join(self.base_dir, "pipeline_state.json")
        if not os.path.exists(self.state_file):
            self._write(default_state())
        self._state = self._read()

    def _read(self):
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            s = default_state()
            self._write(s)
            return s

    def _write(self, state: Dict[str, Any]):
        tmp = self.state_file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
        os.replace(tmp, self.state_file)
        self._state = state

    def get(self):
        return self._state

    def save(self):
        self._write(self._state)

    # helpers
    def mark_script_done(self, path: str):
        self._state["script_done"] = True
        self._state["script_path"] = path
        self.save()

    def mark_image_done(self, idx: int, path: str):
        if idx not in self._state["images_done"]:
            self._state["images_done"].append(idx)
            self._state["images_done"].sort()
        self._state["images_paths"][str(idx)] = path
        self.save()

    def mark_audio_done(self, idx: int, path: str):
        if idx not in self._state["audio_done"]:
            self._state["audio_done"].append(idx)
            self._state["audio_done"].sort()
        self._state["audio_paths"][str(idx)] = path
        self.save()

    def mark_video_done(self, path: str):
        self._state["video_done"] = True
        self._state["video_path"] = path
        self.save()
