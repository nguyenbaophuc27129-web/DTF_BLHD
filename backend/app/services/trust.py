"""
STEG-SHIELD — Device Fingerprint & Trust Score Anti-Spam Service (D6)
Nguyên lý:
  - Băm một chiều (One-way hash): SHA-256(IP + User-Agent + Muối bí mật).
  - Không lưu IP thô → Tuân thủ tuyệt đối Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân.
  - Điểm Trust-Score (0–100, mặc định 100):
      + Thiết bị gửi bình thường: giữ điểm cao.
      + Thiết bị gửi dồn dập (>5 lần/10 phút): trừ 30 điểm.
      + Điểm < 40: Chuyển sang chế độ "Shadow-ban" (cô lập tàng hình).
  - Shadow-ban: Vẫn trả về HTTP 200 thành công để kẻ spam không biết bị bắt bài,
    nhưng ngầm hủy điều phối khẩn cấp (SMS/Email) và gắn cờ tránh làm phiền BGH.
"""
import hashlib
import threading
import time
from collections import defaultdict, deque
from typing import Dict, Tuple

SALT_SECRET = "STEG-SHIELD-DEVICE-SALT-2026"


def compute_device_fingerprint(ip: str, user_agent: str, salt: str = SALT_SECRET) -> str:
    """Tạo mã băm một chiều danh tính thiết bị — không thể dịch ngược ra IP."""
    raw = f"{ip}:{user_agent}:{salt}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class TrustScoreManager:
    def __init__(self, window_seconds: int = 600, burst_threshold: int = 5):
        self.window = window_seconds
        self.burst_threshold = burst_threshold
        self._history: Dict[str, deque[float]] = defaultdict(deque)
        self._scores: Dict[str, int] = defaultdict(lambda: 100)
        self._lock = threading.Lock()

    def check_and_record(self, fingerprint: str) -> Tuple[int, bool]:
        """
        Ghi nhận lần gửi báo cáo của thiết bị.
        Trả về: (trust_score, is_shadow_banned)
        """
        now = time.monotonic()
        with self._lock:
            dq = self._history[fingerprint]
            cutoff = now - self.window
            while dq and dq[0] < cutoff:
                dq.popleft()

            dq.append(now)

            # Nếu gửi vượt ngưỡng trong khung giờ theo dõi -> trừ điểm uy tín
            if len(dq) > self.burst_threshold:
                self._scores[fingerprint] = max(0, self._scores[fingerprint] - 30)

            score = self._scores[fingerprint]
            is_shadow_banned = score < 40
            return score, is_shadow_banned

    def get_score(self, fingerprint: str) -> int:
        with self._lock:
            return self._scores[fingerprint]

    def reset(self) -> None:
        with self._lock:
            self._history.clear()
            self._scores.clear()


trust_manager = TrustScoreManager()
