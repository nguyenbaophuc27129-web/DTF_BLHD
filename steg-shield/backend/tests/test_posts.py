"""
Test /api/posts — cổng học tập (mô phỏng K12Online): CRUD + visibility theo vai.

Điểm chứng minh then chốt:
- Role trong FakeDB seed LOWERCASE cố ý ('gvcn', 'student') — mọi check role trong
  app.main phải .upper() thì test mới xanh (bắt lỗi quên normalize).
- Visibility: STUDENT chỉ thấy ALL + lớp mình; GVCN/GV/BGH thấy toàn trường;
  PHU_HUYNH bị ép post_type=THONG_BAO.
- Cách ly school_id tuyệt đối (mỗi trường chỉ thấy bài của mình).
- Chống XSS đầu vào: post_type/class lạ, tiêu đề script → 400.
"""
from datetime import datetime

from conftest import login_token

def auth(token):
    return {"Authorization": f"Bearer {token}"}


def _add_post(fake_db, pid, school_id="school-1", target_class="ALL",
              post_type="BAI_TAP", author_id="user-gv", author_name="GV TEST",
              title="Bài tập mẫu", subject="Toán"):
    post = {
        "id": pid, "school_id": school_id, "author_id": author_id,
        "author_name": author_name, "post_type": post_type, "subject": subject,
        "title": title, "content": "noi dung plain text", "target_class": target_class,
        "deadline": None, "link_url": None,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    fake_db.posts[pid] = post
    return post


# ===================== XEM BÀI (visibility) =====================

def test_list_posts_requires_auth(client, fake_db):
    _add_post(fake_db, "p1")
    res = client.get("/api/posts")
    assert res.status_code == 401


def test_student_sees_own_class_and_all_only(client, fake_db):
    """HS 11A3: thấy bài ALL + bài 11A3; KHÔNG thấy bài 11A1 (role lowercase cố ý)."""
    _add_post(fake_db, "p-all", target_class="ALL")
    _add_post(fake_db, "p-11a3", target_class="11A3")
    _add_post(fake_db, "p-11a1", target_class="11A1")

    token = login_token(client, "hs@test.vn")
    res = client.get("/api/posts", headers=auth(token))
    assert res.status_code == 200, res.text
    ids = {p["id"] for p in res.json()["posts"]}
    assert ids == {"p-all", "p-11a3"}


def test_student_without_class_sees_only_all(client, fake_db):
    """HS chưa gán lớp: chỉ thấy bài ALL (không lộ bài lớp khác)."""
    _add_post(fake_db, "p-all", target_class="ALL")
    _add_post(fake_db, "p-11a3", target_class="11A3")
    fake_db.users["hs@test.vn"]["assigned_class"] = None

    token = login_token(client, "hs@test.vn")
    res = client.get("/api/posts", headers=auth(token))
    ids = {p["id"] for p in res.json()["posts"]}
    assert ids == {"p-all"}


def test_gvcn_sees_all_school_posts(client, fake_db):
    """GVCN (lowercase role) thấy mọi bài của trường, không bị giới hạn lớp."""
    _add_post(fake_db, "p-all", target_class="ALL")
    _add_post(fake_db, "p-11a3", target_class="11A3")
    _add_post(fake_db, "p-11a1", target_class="11A1")

    token = login_token(client, "gvcn@test.vn")
    res = client.get("/api/posts", headers=auth(token))
    assert res.status_code == 200, res.text
    ids = {p["id"] for p in res.json()["posts"]}
    assert ids == {"p-all", "p-11a3", "p-11a1"}


def test_posts_isolated_by_school(client, fake_db):
    """Bài của trường khác KHÔNG bao giờ hiện dù role gì (cách ly school_id)."""
    _add_post(fake_db, "p-own", target_class="ALL", school_id="school-1")
    _add_post(fake_db, "p-foreign", target_class="ALL", school_id="school-2")

    token = login_token(client, "gvcn@test.vn")
    res = client.get("/api/posts", headers=auth(token))
    ids = {p["id"] for p in res.json()["posts"]}
    assert ids == {"p-own"}


def test_phu_huynh_only_sees_thong_bao(client, fake_db):
    """PH: kể cả đòi type khác, endpoint ép THONG_BAO + lọc lớp con."""
    _add_post(fake_db, "p-tb-all", post_type="THONG_BAO", target_class="ALL")
    _add_post(fake_db, "p-tb-11a3", post_type="THONG_BAO", target_class="11A3")
    _add_post(fake_db, "p-hw", post_type="BAI_TAP", target_class="ALL")

    from app.services.auth_service import create_access_token
    ph = {
        "id": "user-ph", "school_id": "school-1", "email": "ph@test.vn",
        "full_name": "PH TEST", "role": "PHU_HUYNH", "assigned_class": "11A3",
    }
    fake_db.users[ph["email"]] = {
        **ph, "password_hash": fake_db.users["hs@test.vn"]["password_hash"],
        "is_active": True,
    }
    ph_token = create_access_token(
        user_id=ph["id"], email=ph["email"], school_id=ph["school_id"], role=ph["role"]
    )
    res = client.get("/api/posts", headers=auth(ph_token))
    assert res.status_code == 200, res.text
    ids = {p["id"] for p in res.json()["posts"]}
    assert ids == {"p-tb-all", "p-tb-11a3"}   # KHÔNG có p-hw dù đòi type nào


# ===================== TẠO BÀI =====================

def test_create_post_ok_by_lowercase_gvcn_and_audited(client, fake_db):
    """GVCN role lowercase 'gvcn' tạo bài OK → chứng minh endpoint .upper(); audit ghi."""
    token = login_token(client, "gvcn@test.vn")
    res = client.post("/api/posts", headers=auth(token), json={
        "post_type": "BAI_TAP", "title": "Luyện CSC về nhà",
        "content": "Làm bài 1-5 trang 53.", "subject": "Toán",
        "target_class": "11A3", "deadline": "2026-11-30T23:59",
    })
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["id"].startswith("PST-")
    assert data["post_type"] == "BAI_TAP"
    assert data["target_class"] == "11A3"
    assert data["author_id"] == "user-gvcn"
    # audit đã ghi
    assert any("Đăng bài" in a["action"] and a["user_id"] == "user-gvcn"
               for a in fake_db.audits)
    # bài nằm trong DB fake
    assert data["id"] in fake_db.posts


def test_create_post_forbidden_for_student(client, fake_db):
    """HS đăng bài → 403 (role 'student' lowercase — endpoint phải .upper())."""
    token = login_token(client, "hs@test.vn")
    res = client.post("/api/posts", headers=auth(token), json={
        "post_type": "THONG_BAO", "title": "Tự ý thông báo",
    })
    assert res.status_code == 403


def test_create_post_ok_by_subject_teacher(client, fake_db):
    """GV bộ môn (role 'GV') đăng bài — quyền mới của vai GV."""
    token = login_token(client, "gv@test.vn")
    res = client.post("/api/posts", headers=auth(token), json={
        "post_type": "HOC_LIEU", "title": "Tài liệu ôn tập",
        "target_class": "ALL",
    })
    assert res.status_code == 200, res.text
    assert res.json()["post_type"] == "HOC_LIEU"


def test_create_post_rejects_bad_type_class_and_script(client, fake_db):
    """Sai type / class / deadline / tiêu đề script → 400, không lưu gì."""
    token = login_token(client, "gv@test.vn")
    for payload in (
        {"post_type": "SCRIPT", "title": "x"},                       # type lạ
        {"post_type": "BAI_TAP", "title": "x", "target_class": "13Z9"},  # class lạ
        {"post_type": "BAI_TAP", "title": "x", "target_class": "<script>"},  # XSS input
        {"post_type": "BAI_TAP", "title": "x", "deadline": "khong-phai-ngay"},  # deadline sai
        {"post_type": "BAI_TAP", "title": "   "},                    # tiêu đề trống
    ):
        res = client.post("/api/posts", headers=auth(token), json=payload)
        assert res.status_code == 400, f"{payload} → {res.status_code}: {res.text}"
    assert fake_db.posts == {}


# ===================== SỬA / XÓA =====================

def test_patch_post_only_author_or_admin(client, fake_db):
    """GVCN khác sửa bài người khác → 403; tác giả sửa OK."""
    _add_post(fake_db, "p-gv", author_id="user-gv", title="Tiêu đề cũ")

    gvcn = login_token(client, "gvcn@test.vn")
    res = client.patch("/api/posts/p-gv", headers=auth(gvcn),
                       json={"title": "Đổi tiêu đề trộm"})
    assert res.status_code == 403

    gv = login_token(client, "gv@test.vn")
    res = client.patch("/api/posts/p-gv", headers=auth(gv),
                       json={"title": "Tiêu đề mới"})
    assert res.status_code == 200, res.text
    assert res.json()["title"] == "Tiêu đề mới"
    assert fake_db.posts["p-gv"]["title"] == "Tiêu đề mới"


def test_delete_post_bgh_can_delete_others_and_404_after(client, fake_db):
    """HS/GV xóa bài người khác → 403; BGH xóa được; xóa lần nữa → 404."""
    # Tác giả là psychologist — KHÔNG ai login bằng user này trong test
    _add_post(fake_db, "p-del", author_id="user-psychologist", title="Bài sẽ bị xóa")

    hs = login_token(client, "hs@test.vn")
    res = client.delete("/api/posts/p-del", headers=auth(hs))
    assert res.status_code == 403

    gv = login_token(client, "gv@test.vn")
    res = client.delete("/api/posts/p-del", headers=auth(gv))
    assert res.status_code == 403   # GV thường KHÔNG xóa bài người khác

    bgh = login_token(client, "bgh@test.vn")
    res = client.delete("/api/posts/p-del", headers=auth(bgh))
    assert res.status_code == 200, res.text
    assert res.json()["ok"] is True
    assert "p-del" not in fake_db.posts

    res = client.delete("/api/posts/p-del", headers=auth(bgh))
    assert res.status_code == 404
