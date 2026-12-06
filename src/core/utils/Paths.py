import sys
import os

__all__ = ["get_executable_path", "get_last_state", "get_languages", "get_profile_json"]

def get_executable_path():
    return os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else "."

def get_last_state():
    return get_executable_path() + "/lastState.json"

def get_profile_json(profile) -> str:
    return profile.root+"/profile.json"

def get_languages(root):
    return root+"./languages"