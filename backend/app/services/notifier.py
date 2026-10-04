"""
STEG-SHIELD Notifier
Gửi email cảnh báo qua SMTP (Brevo free 300 mail/ngày, hoặc Gmail app-password).
Email được gửi bằng FastAPI BackgroundTask để không chặn response.

SMS Cấp 4: mô phỏng (ghi notification + log) — đủ cho demo thí điểm.
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Tuple

from app.core.config import settings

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
