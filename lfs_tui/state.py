import json, pathlib, time

STATE_PATH = pathlib.Path("lfs.state.json")

def load() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return {"version": 1, "done": [], "log": []}

def save(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2))

def mark_done(state: dict, step_id: str) -> None:
    if step_id not in state["done"]:
        state["done"].append(step_id)
    state["log"].append({"step": step_id, "ts": time.time()})
    save(state)