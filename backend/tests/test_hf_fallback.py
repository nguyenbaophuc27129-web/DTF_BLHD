"""
Test 3.7 — HF Inference API trong ai_engine:
  - Không cấu hình HF_MODEL_ID → rule-based như cũ (không gọi mạng)
  - HF lỗi/timeout → fallback rule-based, không crash
  - HF trả cấp cao hơn → nâng cấp kết quả
"""
import httpx
import pytest

from app.models.schema import EvidenceData
from app.services import ai_engine as ai_module
from app.services.ai_engine import ai_engine


def _ev(text):
    return EvidenceData(messages=[text], description=None)


@pytest.mark.asyncio
async def test_no_hf_config_uses_rule_based(monkeypatch):
    assert not ai_module.settings.HF_MODEL_ID
    result = await ai_engine.analyze_report(_ev("Chúng nó đe dọa tống tiền và dọa bêu rếu clip"))
    assert result.level == "3"  # rule-based thuần


@pytest.mark.asyncio
async def test_hf_error_falls_back(monkeypatch):
    monkeypatch.setattr(ai_module.settings, "HF_MODEL_ID", "me/phobert-stegshield")

    def boom(*a, **kw):
        raise httpx.ConnectError("mạng chết")

    monkeypatch.setattr(ai_module.httpx, "post", boom)
    result = await ai_engine.analyze_report(_ev("hai đứa cãi nhau nhỏ"))
    assert result.level == "1"  # rule-based vẫn chạy, không crash


@pytest.mark.asyncio
async def test_hf_upgrades_level(monkeypatch):
    monkeypatch.setattr(ai_module.settings, "HF_MODEL_ID", "me/phobert-stegshield")

    class FakeResp:
        status_code = 200
        def json(self):
            return [[{"label": "bao_luc_vat_ly", "score": 0.93}]]  # L4

    monkeypatch.setattr(ai_module.httpx, "post", lambda *a, **kw: FakeResp())
    # Rule-based chỉ thấy "cãi nhau" (L1) — HF nhận diện L4 → phải lấy L4
    result = await ai_engine.analyze_report(_ev("hai đứa cãi nhau nhỏ"))
    assert result.level == "4"
    assert result.confidence >= 0.9


@pytest.mark.asyncio
async def test_hf_never_downgrades(monkeypatch):
    monkeypatch.setattr(ai_module.settings, "HF_MODEL_ID", "me/phobert-stegshield")

    class FakeResp:
        status_code = 200
        def json(self):
            return [[{"label": "binh_thuong", "score": 0.99}]]  # HF bảo bình thường

    monkeypatch.setattr(ai_module.httpx, "post", lambda *a, **kw: FakeResp())
    # Rule-based thấy tín hiệu L3 → không được bị HF kéo xuống
    result = await ai_engine.analyze_report(_ev("Chúng nó đe dọa tống tiền và dọa bêu rếu clip"))
    assert result.level == "3"
