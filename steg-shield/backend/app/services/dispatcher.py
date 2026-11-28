"""
STEG-SHIELD Dispatcher 2.0 — DB-backed
Điều phối báo cáo theo cấp độ, ghi vào bảng dispatches + notifications,
gửi email L3/L4 qua notifier (BackgroundTask).

Route theo cấp độ:
  L1 → GVCN | L2 → Tổ tư vấn tâm lý | L3 → GVCN + BGH | L4 → BGH + Admin (SMS 113 mô phỏng)
"""
from typing import Any, Dict, Optional

from fastapi import BackgroundTasks

from app.core.config import settings
from app.core.database import db_service
from app.services import notifier

DISPATCH_ROUTES: Dict[int, list] = {
    1: ["gvcn"],
    2: ["psychologist"],
    3: ["gvcn", "principal"],
    4: ["principal", "admin"],
}

NOTIFICATION_TEMPLATES: Dict[int, Dict[str, str]] = {
    1: {
        "title": "Báo cáo mâu thuẫn học sinh",
        "content": "Có một mâu thuẫn nhỏ cần sự hòa giải. Vui lòng kiểm tra dashboard và tổ chức tiết sinh hoạt lớp.",
    },
    2: {
        "title": "CẢNH BÁO: Dấu hiệu tẩy chay/nói xấu",
        "content": "Phát hiện dấu hiệu cô lập, tẩy chay học sinh. Cần can thiệp của Tổ tư vấn tâm lý.",
    },
    3: {
        "title": "🚨 KHẨN CẤP: Đe dọa danh dự/sức khỏe",
        "content": "Đe dọa trực tiếp đến danh dự hoặc sức khỏe học sinh. Cần BGH can thiệp NGAY.",
    },
    4: {
        "title": "🔴 BÁO ĐỘNG ĐỎ: Bạo lực vật lý",
        "content": "BẠO LỰC VẬT LÝ! Kích hoạt quy trình khẩn cấp theo Nghị định 80/2017/NĐ-CP. Thông báo cơ quan chức năng.",
    },
}


def dispatch_report(
    report_id: str,
    school_id: str,
    level: int,
    background_tasks: Optional[BackgroundTasks] = None,
) -> Dict[str, Any]:
    """
    Điều phối 1 báo cáo:
      1. Tìm user theo route của cấp độ
      2. Tạo notification in-app cho từng user
      3. Ghi dispatch record (hỗ trợ tái điều phối khi AI nâng cấp)
      4. Email L3/L4 (BackgroundTask), SMS 113 mô phỏng ở L4
    """
    level = int(level)
    roles = DISPATCH_ROUTES.get(level, DISPATCH_ROUTES[1])
    users = db_service.get_users_by_roles(school_id, roles)

    tpl = NOTIFICATION_TEMPLATES.get(level, NOTIFICATION_TEMPLATES[1])
    ntype = (
        "emergency_alert" if level == 4
        else "report_assigned" if level == 3
        else "new_report"
    )

    emails: list = []
    for user in users:
        db_service.create_notification(
            user_id=user["id"],
            report_id=report_id,
            type_=ntype,
            title=tpl["title"],
            content=tpl["content"],
        )
        if user.get("email"):
            emails.append(user["email"])

    db_service.create_dispatch(report_id=report_id, level=level, target_roles=roles)

    # Email thật cho L3/L4 — gửi nền, không chặn response
    if level in (3, 4) and background_tasks is not None and emails:
        subject, html = notifier.build_alert_email(report_id, level, tpl["content"])
        background_tasks.add_task(notifier.send_email, emails, subject, html)

    # SMS thật cho L3/L4 qua eSMS gateway — gửi nền song song với email
    # (khoảnh khắc 1 của buổi thi: nộp → email + SMS BGH trong 60 giây).
    # Chưa cấu hình SMS_API_KEY/ALERT_SMS_PHONES → notifier tự ghi log mô phỏng.
    if level in (3, 4) and background_tasks is not None:
        phones = [p.strip() for p in (settings.ALERT_SMS_PHONES or "").split(",") if p.strip()]
        if phones:
            sms_text = notifier.build_alert_sms(report_id, level)
            background_tasks.add_task(notifier.send_sms, phones, sms_text)
        else:
            print(f"🔴 [SMS MÔ PHỎNG] Báo cáo {report_id} Cấp {level} — chưa cấu hình ALERT_SMS_PHONES")

    return {
        "level": level,
        "target_roles": roles,
        "notified_users": len(users),
        "emails": emails,
    }
