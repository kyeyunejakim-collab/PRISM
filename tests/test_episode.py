import time

import pytest

from prism.episode import EpisodeRecorder, REQUIRED_PHASES


def _record_complete_episode():
    recorder = EpisodeRecorder("test-instance", action="A*")
    for phase in REQUIRED_PHASES:
        with recorder.phase(phase):
            time.sleep(0.000001)
    return recorder.finish()


def test_episode_records_all_frozen_cost_components():
    record = _record_complete_episode()

    assert record.complete()
    assert set(record.phase_ns) == set(REQUIRED_PHASES)
    assert record.accounted_time_ns > 0
    assert record.wall_time_ns >= record.accounted_time_ns
    assert record.unaccounted_time_ns >= 0

    payload = record.to_dict()
    assert payload["complete"] is True
    assert payload["action"] == "A*"
    assert set(payload["phase_ns"]) == set(REQUIRED_PHASES)


def test_episode_rejects_duplicate_phase():
    recorder = EpisodeRecorder("duplicate")
    with recorder.phase("observation"):
        pass

    with pytest.raises(RuntimeError):
        with recorder.phase("observation"):
            pass


def test_episode_rejects_unknown_phase():
    recorder = EpisodeRecorder("unknown")
    with pytest.raises(ValueError):
        with recorder.phase("not-a-cost-component"):
            pass


def test_episode_prevents_nested_timing():
    recorder = EpisodeRecorder("nested")
    with recorder.phase("observation"):
        with pytest.raises(RuntimeError):
            with recorder.phase("decision"):
                pass
