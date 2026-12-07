"""
STEG-SHIELD Dispatcher 2.0 — DB-backed
Điều phối báo cáo theo cấp độ, ghi vào bảng dispatches + notifications,
gửi email L3/L4 qua notifier (BackgroundTask).

Route theo cấp độ (bộ vai chuẩn uppercase — get_users_by_roles quy chuẩn qua
canon_role nên vẫn khớp dữ liệu/test dùng bộ chữ cũ lowercase):
  L1 → GVCN (hòa giải tại lớp)
  L2 → TTL + GVCN (Tổ Tư vấn Tâm lý chủ trì — bạo lực trắng)
  L3 → BGH + GVCN + TTL (BGH chủ trì — đe dọa/tống tiền)
  L4 → BGH + SUPER_ADMIN (báo động ĐỎ đa điểm nhận kiểu PCCC: mọi điện thoại
       trong ALERT_SMS_PHONES nhận SMS cùng lúc, không phụ thuộc 1 người)
"""
from typing import Any, Dict, Optional

from fastapi import BackgroundTasks

from app.core.config import settings
from app.core.database import db_service
from app.services import notifier

DISPATCH_ROUTES: Dict[int, list] = {
    1: ["GVCN"],
    2: ["TTL", "GVCN"],
    3: ["BGH", "GVCN", "TTL"],
    4: ["BGH", "SUPER_ADMIN"],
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

# Time-Lock Escrow — phiếu quá SLA chưa xong → tự báo cấp trên (chống ém nhẹm)
SLA_ESCALATION_TEMPLATE = {
    "title": "⚠️ QUÁ HẠN SLA — TỰ ĐỘNG BÁO CẤP GIÁM SÁT",
    "content": (
        "Vụ việc chưa được cập nhật trạng thái quá thời hạn cam kết. Hệ thống "
        "đã TỰ ĐỘNG chuyển hồ sơ lên cấp giám sát (Sở GD&ĐT) theo cơ chế "
        "Time-Lock. Vui lòng xử lý ngay và cập nhật trạng thái."
    ),
}

# Kênh vượt cấp — thông báo TRUNG TÍNH cho Sở GD&ĐT. KHÔNG gửi email/SMS về
# trường: người bị tố (có thể là chính cán bộ quản lý trường) không được báo động.
DOET_NOTIFY_TEMPLATE = {
    "title": "Hồ sơ vượt cấp mới — chờ Thanh tra tiếp nhận",
    "content": (
        "Có một hồ sơ được học sinh gửi trực tiếp lên Sở GD&ĐT qua kênh vượt "
        "cấp (nội dung mã hóa bằng khóa công khai của Sở). Vui lòng mở "
        "trang Sở GD&ĐT, dùng khóa riêng của Thanh tra để giải mã và tiếp nhận."
    ),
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


def dispatch_doet_report(
    report_id: str,
    background_tasks: Optional[BackgroundTasks] = None,
) -> Dict[str, Any]:
    """
    Điều phối hồ sơ VƯỢT CẤP — CHỈ thông báo Sở GD&ĐT, KHÔNG đụng trường.

    Khác dispatch_report thường: hồ sơ tố cáo cán bộ/giáo viên/BGH → gửi
    email/SMS về trường = báo động cho chính người bị tố. Do đó:
      - Notification in-app cho mọi user vai SO_GDDT (toàn hệ thống)
      - Ghi dispatch record ["SO_GDDT"]
      - KHÔNG email/SMS cho trường, KHÔNG notification BGH/GVCN/TTL
    """
    users = db_service.get_users_by_role_all("SO_GDDT")
    tpl = DOET_NOTIFY_TEMPLATE

    for u in users:
        db_service.create_notification(
            user_id=u["id"],
            report_id=report_id,
            type_="doet_new_report",
            title=tpl["title"],
            content=tpl["content"],
        )

    db_service.create_dispatch(report_id=report_id, level=3, target_roles=["SO_GDDT"])

    return {
        "level": 3,
        "target_roles": ["SO_GDDT"],
        "notified_users": len(users),
        "emails": [],  # chủ đích rỗng — không email ai, tránh lộ hồ sơ
    }


def escalate_sla_breach(
    report: Dict[str, Any],
    background_tasks: Optional[BackgroundTasks] = None,
) -> Dict[str, Any]:
    """
    Time-Lock Escrow — hạng mục gợi ý "Hộp đen khóa thời gian":
    phiếu quá SLA chưa 'resolved'/'false_alarm' → hệ thống TỰ ĐỘNG:
      1. Thông báo cho toàn bộ BGH + quản trị (nhiều người cùng tiếp nhận —
         kiểu PCCC: không phụ thuộc vào 1 điện thoại)
      2. Ghi dispatch record lên cấp giám sát (SO_GDDT) — Sở thấy SLA vỡ trên
         bảng giám sát liên trường, trường không thể ém nhẹm số liệu
      3. Email/SMS cảnh báo tận điện thoại (nếu đã cấu hình gateway)

    Chỉ dùng metadata (id, cấp độ, hạn) — không đụng nội dung phiếu.
    """
    school_id = report["school_id"]
    level = int(report.get("level") or report.get("severity_level") or 1)
    tpl = SLA_ESCALATION_TEMPLATE

    users = db_service.get_users_by_roles(school_id, ["BGH", "SUPER_ADMIN"])
    emails: list = []
    for u in users:
        db_service.create_notification(
            user_id=u["id"],
            report_id=report["id"],
            type_="emergency_alert",
            title=tpl["title"],
            content=tpl["content"],
        )
        if u.get("email"):
            emails.append(u["email"])

    db_service.create_dispatch(report_id=report["id"], level=level, target_roles=["SO_GDDT"])

    if background_tasks is not None and emails:
        subject, html = notifier.build_alert_email(report["id"], level, tpl["content"])
        background_tasks.add_task(notifier.send_email, emails, subject, html)
    phones = [p.strip() for p in (settings.ALERT_SMS_PHONES or "").split(",") if p.strip()]
    if background_tasks is not None and phones:
        sms_text = (
            f"STEG-SHIELD CANH BAO: phieu {report['id']} Cap {level} QUA HAN SLA — "
            f"tu dong bao So GD&DT. Xu ly ngay."
        )
        background_tasks.add_task(notifier.send_sms, phones, sms_text)
    elif not phones:
        print(f"⚠️ [SLA ESCALATE] {report['id']} Cấp {level} quá hạn — chưa cấu hình ALERT_SMS_PHONES")

    return {"escalated": True, "notified": len(users), "report_id": report["id"]}
