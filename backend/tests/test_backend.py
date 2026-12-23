import numpy as np
import pytest
from fastapi.testclient import TestClient

from rl.bandit import VARIANTS, PromptBandit
from rl.reward import CHECKPOINT_WEIGHTS, compute_reward


def test_weights_add_up_to_one():
    assert sum(CHECKPOINT_WEIGHTS.values()) == pytest.approx(1.0)


def test_reward_counts_only_passed_checkpoints():
    results = [
        {"name": "accurate_and_grounded", "passed": True},
        {"name": "coherent_teaching_flow", "passed": True},
        {"name": "teaches_by_example", "passed": False},
        {"name": "made_up_checkpoint", "passed": True},
    ]
    assert compute_reward(results) == pytest.approx(0.35)


def test_bandit_learns_the_best_variant():
    np.random.seed(0)
    bandit = PromptBandit(VARIANTS)
    for _ in range(50):
        bandit.update("v2_storytelling", 1.0)
        bandit.update("v1_structured", 0.0)
    picks = [bandit.select_variant() for _ in range(200)]
    assert picks.count("v2_storytelling") > 150


def test_select_prompt_returns_real_prompt_file(client):
    r = client.post("/select-prompt", json={"topic": "Photosynthesis"})
    assert r.status_code == 200
    body = r.json()
    assert body["variant_id"] in VARIANTS
    assert body["prompt_content"] != "Please write a lesson."  # the file was found


def test_reward_outside_0_to_1_is_rejected(client):
    r = client.post("/update-reward", json={"variant_id": "v1_structured", "reward": 5})
    assert r.status_code == 422


def test_unknown_variant_is_rejected(client):
    r = client.post("/update-reward", json={"variant_id": "v9_made_up", "reward": 1})
    assert r.status_code == 404


def test_learning_survives_a_restart(client):
    for _ in range(5):
        client.post("/update-reward", json={"variant_id": "v4_socratic", "reward": 1.0})
    before = client.get("/stats").json()["v4_socratic"]

    import main
    from rl.bandit import PromptBandit as Fresh

    main.bandit = Fresh(VARIANTS)  # simulate a restart: memory is empty again
    with TestClient(main.app) as restarted:  # startup replays the saved rewards
        after = restarted.get("/stats").json()["v4_socratic"]
    assert after == pytest.approx(before)
    assert after > 0.5
