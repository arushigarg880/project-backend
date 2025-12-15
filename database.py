# Simple in-memory DB (replace later with MongoDB)

_db = {
    "users": {},
    "history": []
}

def add_user(username: str, data: dict):
    _db["users"][username] = data

def save_history(entry: dict):
    _db["history"].append(entry)

def get_history(limit: int | None = None):
    if limit:
        return _db["history"][-limit:]
    return _db["history"]
