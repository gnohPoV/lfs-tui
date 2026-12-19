import os

LANGS = ("en", "vi")

STRINGS = {
    "en": {
        "steps": "{n} steps",
        "done": "{done}/{total} done",
        "select_step": "select a step",
        "quit": "quit",
        "run": "run",
        "next": "next",
        "stop": "stop",
        "stopped": "stopped",
        "killed": "killed",
        "filter_stub": "(filter stub — type in future)",
        "host": "host",
        "chroot": "chroot",
    },
    "vi": {
        "steps": "{n} bước",
        "done": "xong {done}/{total}",
        "select_step": "chọn một bước",
        "quit": "thoát",
        "run": "chạy",
        "next": "tiếp",
        "stop": "dừng",
        "stopped": "đã dừng",
        "killed": "đã kết thúc",
        "filter_stub": "(bộ lọc — sẽ làm sau)",
        "host": "host",
        "chroot": "chroot",
    },
}

def lang() -> str:
    env = os.environ.get("LFS_TUI_LANG", "en").lower()
    return env if env in LANGS else "en"

def t(key: str, **kw) -> str:
    s = STRINGS[lang()].get(key, STRINGS["en"].get(key, key))
    return s.format(**kw) if kw else s