from pathlib import Path

from file_organizer_bot.state import StateStore


def test_state_store_persists_pending_and_stats(tmp_path: Path):
    state_path = tmp_path / "state.json"
    store = StateStore(state_path)

    store.add_pending("/tmp/a.txt")
    store.bump_stat("files_organized")

    reloaded = StateStore(state_path)
    assert "/tmp/a.txt" in reloaded.state["pending"]
    assert reloaded.state["stats"]["files_organized"] == 1
