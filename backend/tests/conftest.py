import os
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    # A fresh database and a fresh bandit for every test.
    from fastapi.testclient import TestClient

    import main
    from memory import store
    from rl.bandit import VARIANTS, PromptBandit

    monkeypatch.setattr(store, "DB_PATH", str(tmp_path / "memory.db"))
    fresh = PromptBandit(VARIANTS)
    monkeypatch.setattr(main, "bandit", fresh)
    with TestClient(main.app) as c:
        yield c
