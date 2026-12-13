import json
from pathlib import Path

MAX_RETRIES = 3


class ConfigLoader:
    def load(self, path):
        return json.loads(Path(path).read_text())


async def fetch_user(user_id):
    return {"id": user_id}
