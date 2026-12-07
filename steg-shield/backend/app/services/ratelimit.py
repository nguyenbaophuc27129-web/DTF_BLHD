"""
Rate limit đơn giản (sliding window, in-memory) — đủ cho 1 instance Railway pilot.
Bảo vệ: spam nộp báo cáo (làm đầy bucket) và dò mã bảo mật (brute-force challenge).

Không cần Redis: mỗi instance tự giữ bộ đếm; nếu sau này scale nhiều instance
thì đổi sang Upstash Redis với cùng giao diện.
"""
import threading
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        """Ghi nhận 1 request của key; vượt giới hạn → HTTP 429."""
        now = time.monotonic()
        with self._lock:
            dq = self._hits[key]
            cutoff = now - self.window
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= self.max_requests:
                retry_after = int(dq[0] + self.window - now) + 1
                raise HTTPException(
                    429,
                    f"Bạn gửi quá nhiều yêu cầu. Vui lòng thử lại sau {retry_after} giây.",
                )
            dq.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


# Nộp báo cáo: 10 lần / phút / IP (học sinh hợp lệ không cần quá 1-2 lần)
submit_limiter = RateLimiter(max_requests=10, window_seconds=60)

# Nộp báo cáo: 30 lần / NGÀY / IP — lớp 2 chống spam báo động giả trong story
# "Daily Salted IP Rate-Limiting" (fingerprint muối có sẵn trong trust.py).
# 30 gấp 15-30x nhu cầu thật (1 HS tối đa 1-2 phiếu/ngày) → không ảnh hưởng
# người dùng chính đáng, kể cả WiFi NAT hội trường.
daily_limiter = RateLimiter(max_requests=30, window_seconds=86400)

# Xác minh mã bảo mật: 5 lần / phút / IP — chặn dò mã theo kiểu brute-force
challenge_limiter = RateLimiter(max_requests=5, window_seconds=60)

# Trang /verify công khai (tra SHA-256): 20 lần / phút / IP — giới hạn lịch sự,
# không nhằm chống dò (không gian 2^256 không dò nổi) mà chống spam.
verify_limiter = RateLimiter(max_requests=20, window_seconds=60)

# Cầu truy vết 2 chiều /track (mã 6 ký tự): 10 lần / phút / IP — không gian dò
# 31^6 ≈ 887 triệu tổ hợp + giới hạn này = brute-force vô vọng.
track_limiter = RateLimiter(max_requests=10, window_seconds=60)


def client_ip(request: Request) -> str:
    """IP thật của client (sau proxy cần đọc X-Forwarded-For — Railway tự set)."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
