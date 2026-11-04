"""
Test trust.py — Device Fingerprint, Trust Score, and Shadow-ban logic.
"""
from app.services.trust import (
    compute_device_fingerprint,
    TrustScoreManager,
)


def test_fingerprint_deterministic():
    fp1 = compute_device_fingerprint("192.168.1.1", "Mozilla/5.0")
    fp2 = compute_device_fingerprint("192.168.1.1", "Mozilla/5.0")
    assert fp1 == fp2
    assert len(fp1) == 64


def test_fingerprint_unique_for_different_clients():
    fp1 = compute_device_fingerprint("192.168.1.1", "Mozilla/5.0")
    fp2 = compute_device_fingerprint("192.168.1.2", "Mozilla/5.0")
    assert fp1 != fp2


def test_trust_score_drops_on_burst():
    mgr = TrustScoreManager(window_seconds=60, burst_threshold=3)
    fp = "test-device-fingerprint"

    # 3 requests đầu: điểm 100, không shadow-ban
    for _ in range(3):
        score, shadow = mgr.check_and_record(fp)
        assert score == 100
        assert not shadow

    # Lần 4: vượt threshold -> giảm điểm 100 -> 70
    score, shadow = mgr.check_and_record(fp)
    assert score == 70
    assert not shadow

    # Lần 5: giảm tiếp 70 -> 40
    score, shadow = mgr.check_and_record(fp)
    assert score == 40
    assert not shadow

    # Lần 6: giảm tiếp 40 -> 10 (< 40 -> SHADOW-BAN kích hoạt)
    score, shadow = mgr.check_and_record(fp)
    assert score == 10
    assert shadow is True
