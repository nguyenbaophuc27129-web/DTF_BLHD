"""
STEG-SHIELD Notifier
Gửi email cảnh báo qua SMTP (Brevo free 300 mail/ngày, hoặc Gmail app-password)
và SMS thật qua eSMS.vn REST API cho cấp 3/4.
Cả hai được gửi bằng FastAPI BackgroundTask để không chặn response.

Biến môi trường SMS:
  SMS_API_KEY, SMS_API_SECRET — tài khoản esms.vn (nạp trước 300–500k)
  SMS_BRANDNAME  — tên brandname đã đăng ký với eSMS
  SMS_SANDBOX=1  — chế độ test của eSMS: KHÔNG tốn phí, KHÔNG gửi thật
  ALERT_SMS_PHONES — SĐT BGH nhận cảnh báo, phân cách bằng dấu phẩy
Chưa cấu hình → SMS chỉ ghi log (mô phỏng), hệ thống không crash.
"""
import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Tuple

import httpx

from app.core.config import settings

ESMS_SEND_URL = "https://rest.esms.vn/MainService.svc/json/SendMultipleMessage_V4_post_json/"

# Nội dung email theo cấp độ (chỉ L3/L4 mới gửi email)
ALERT_EMAILS = {
    3: {
        "subject": "🚨 [STEG-SHIELD] KHẨN: Báo cáo đe dọa danh dự/sức khỏe #{report_id}",
        "heading": "Cảnh báo Cấp 3 — Đe dọa danh dự/nhân phẩm",
        "body": (
            "Hệ thống STEG-SHIELD vừa nhận một báo cáo được pre-triage ở "
            "<b>Cấp 3</b>. Vui lòng mở Dashboard, giải mã bằng chứng bằng mã "
            "bảo mật trường và xác minh trong 24 giờ."
        ),
    },
    4: {
        "subject": "🔴 [STEG-SHIELD] BÁO ĐỘNG ĐỎ — Bạo lực vật lý #{report_id}",
        "heading": "BÁO ĐỘNG ĐỎ — Cấp 4: Bạo lực vật lý",
        "body": (
            "Một báo cáo <b>Cấp 4</b> vừa được gửi. Theo Nghị định 80/2017/NĐ-CP, "
            "cần xác minh NGAY, bảo đảm an toàn cho học sinh và thông báo cơ quan "
            "chức năng khi có căn cứ. Mở Dashboard để giải mã bằng chứng."
        ),
    },
}


def send_email(to: List[str], subject: str, html: str) -> bool:
    """Gửi 1 email HTML. Trả False (không raise) nếu SMTP chưa cấu hình/lỗi."""
    if not to:
        return False
    if not (settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD):
        print(f"[notifier] SMTP chưa cấu hình — BỎ QUA gửi tới {to}: {subject}")
        return False
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
        msg["To"] = ", ".join(to)
        msg["Subject"] = subject
        msg.attach(MIMEText(html, "html", "utf-8"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(msg["From"], to, msg.as_string())
        print(f"[notifier] Đã gửi email tới {to}: {subject}")
        return True
    except Exception as e:
        print(f"[notifier] Gửi email thất bại ({to}): {e}")
        return False


def build_alert_email(report_id: str, level: int, content: str) -> Tuple[str, str]:
    """Tạo (subject, html) cho email cảnh báo L3/L4."""
    tpl = ALERT_EMAILS.get(level) or ALERT_EMAILS[3]
    subject = tpl["subject"].format(report_id=str(report_id)[:8].upper())
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:560px;margin:auto">
      <div style="background:{'#c0392b' if level == 4 else '#e67e22'};color:#fff;padding:16px 20px;border-radius:8px 8px 0 0">
        <h2 style="margin:0">{tpl['heading']}</h2>
      </div>
      <div style="border:1px solid #e0e0e0;border-top:none;padding:20px;border-radius:0 0 8px 8px">
        <p>Mã báo cáo: <b style="font-family:monospace">{report_id}</b></p>
        <p>{tpl['body']}</p>
        <p style="color:#555">{content}</p>
        <a href="{settings.FRONTEND_URL}/dashboard"
           style="display:inline-block;background:#1d4ed8;color:#fff;padding:10px 18px;
                  border-radius:6px;text-decoration:none;margin-top:8px">
          Mở Dashboard STEG-SHIELD
        </a>
      </div>
    </div>
    """
    return subject, html


# ===== SMS (eSMS.vn) =====

def normalize_phone(phone: str) -> str:
    """Chuẩn hóa SĐT về định dạng 84xxx… (yêu cầu của eSMS)."""
    p = re.sub(r"[^\d+]", "", (phone or "").strip())
    if p.startswith("+84"):
        p = p[3:]
    elif p.startswith("84"):
        p = p[2:]
    elif p.startswith("0"):
        p = p[1:]
    return "84" + p


def build_alert_sms(report_id: str, level: int) -> str:
    """
    Nội dung SMS cảnh báo L3/L4 — viết KHÔNG DẤU (IsUnicode=0: 160 ký tự/tin,
    rẻ hơn tin Unicode ~2 lần) và KHÔNG bao giờ chứa nội dung bằng chứng
    (zero-knowledge: chỉ có mã báo cáo + yêu cầu mở dashboard).
    """
    rid = str(report_id)[:8].upper()
    if int(level) >= 4:
        return (
            f"CANH BAO DO STEG-SHIELD: bao luc vat ly (cap 4). "
            f"Bao cao #{rid} vua duoc gui. Mo dashboard de giai ma & xac minh NGAY (ND 80/2017)."
        )
    return (
        f"CANH BAO STEG-SHIELD: de doa danh du/suc khoe (cap 3). "
        f"Bao cao #{rid} vua duoc gui. Xac minh trong 24h theo SLA truong."
    )


def send_sms(phones: List[str], content: str) -> bool:
    """
    Gửi SMS cảnh báo tới danh sách SĐT BGH qua eSMS.vn (SmsType 2 — CSKH).
    Chưa cấu hình SMS_API_KEY/SMS_API_SECRET → chỉ ghi log (mô phỏng), không raise.
    Trả True nếu eSMS xác nhận nhận gửi (CodeResult=100).
    """
    normalized = [normalize_phone(p) for p in phones if p and p.strip()]
    if not normalized:
        return False
    if not (settings.SMS_API_KEY and settings.SMS_API_SECRET):
        print(f"[notifier] SMS chưa cấu hình — MÔ PHỎNG gửi tới {normalized}: {content[:60]}…")
        return False
    try:
        payload: dict = {
            "ApiKey": settings.SMS_API_KEY,
            "SecretKey": settings.SMS_API_SECRET,
            "Content": content,
            "Phone": ",".join(normalized),
            "SmsType": "2",        # tin chăm sóc khách hàng
            "IsUnicode": "0",      # tin không dấu — 160 ký tự/tin
        }
        if settings.SMS_BRANDNAME:
            payload["Brandname"] = settings.SMS_BRANDNAME
        if settings.SMS_SANDBOX:
            payload["Sandbox"] = "1"  # chế độ test của eSMS — không tốn phí
        resp = httpx.post(ESMS_SEND_URL, json=payload, timeout=20)
        data = resp.json()
        ok = str(data.get("CodeResult")) == "100"
        detail = data.get("ErrorMessage") or data.get("CodeResult")
        print(f"[notifier] SMS eSMS {'ĐÃ GỬI' if ok else 'LỖI'} ({detail}) → {normalized}")
        return ok
    except Exception as e:
        print(f"[notifier] Gửi SMS thất bại ({normalized}): {e}")
        return False
