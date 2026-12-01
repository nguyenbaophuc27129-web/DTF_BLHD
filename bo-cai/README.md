# BO-CAI — BỘ CÀI THÍ ĐIỂM STEG-SHIELD (đóng gói chuẩn)

> Mục tiêu: **một bộ duy nhất** giúp cài STEG-SHIELD cho 1 trường mới từ số 0,
> hoặc bật demo offline kit trong vài phút — KHÔNG cần hỏi lại ai trong nhóm.
> Chi phí: **0 đồng** (mọi dịch vụ dùng gói miễn phí).

## Bộ này gồm gì

```
bo-cai/
├── README.md                  ← bạn đang đọc (chọn lộ trình)
├── CAI_DAT_TRUONG_MOI.md      ← QUY TRÌNH CÀI 1 TRƯỜNG MỚI (bảng 8 chỗ địa phương hóa)
├── CHECKLIST_NGHIEM_THU.md    ← ~30 mục tick trước khi go-live / trước khi demo cho BGK
├── kiem_tra_bo_cai.py         ← script kiểm tra môi trường tự động (chạy TRƯỚC khi cài)
├── chay_demo_offline.bat      ← Windows: double-click mở cả 2 server demo
└── chay_demo_offline.sh       ← macOS/Linux/Git Bash: bash chay_demo_offline.sh
```

## Chọn lộ trình (30 giây)

| | LỘ TRÌNH A — ONLINE | LỘ TRÌNH B — OFFLINE |
|---|---|---|
| **Dùng khi nào** | Thí điểm THẬT tại trường mới (HS báo cáo từ điện thoại của chúng, chạy 2–4 tuần) | Demo gian hàng TECHFEST, demo cho BGH, thử nghiệm nội bộ, mạng chán |
| **Nằm ở đâu** | Internet (Supabase + Railway + Vercel, gói free) | 1 laptop + hotspot điện thoại |
| **Tài khoản cloud** | Cần tạo 3 tài khoản free (Supabase/Railway/Vercel) | Không cần gì |
| **Hướng dẫn** | `CAI_DAT_TRUONG_MOI.md` Phần A (chi tiết nền tảng trong `steg-shield/DEPLOYMENT.md`) | `CAI_DAT_TRUONG_MOI.md` Phần B |
| **Thời gian cài lần đầu** | ~2–3 giờ | ~15 phút (đã có sẵn SQLite seed DVT) |
| **Chi phí** | 0đ | 0đ |

## Thứ tự chuẩn khi cài (cả 2 lộ trình)

```
1. Chạy kiểm tra môi trường   python bo-cai/kiem_tra_bo_cai.py
2. Cài theo lộ trình          A (online) hoặc B (offline)
3. Địa phương hóa trường mới  bảng 8 chỗ trong CAI_DAT_TRUONG_MOI.md
4. Chạy kiểm chứng            bo-cai/CHECKLIST_NGHIEM_THU.md — tick hết mới go-live
5. Ghi biên bản               ngày cài + ai cài + số checklist pass → nạp Evidence Pack trang 5/6
```

## Vì sao bộ này quan trọng cho tranh giải

- Đối thủ là **startup có doanh thu** — lợi thế duy nhất của mình là chứng minh được
  giải pháp **nhân rộng được**. Bộ cài + checklist nghiệm thu = bằng chứng
  "trường thứ 2 cài được trong 1 buổi, không cần lập trình viên".
- Đúng luận điểm AMMEKYC: giải pháp tốt phải đo được và **cài được**, không chỉ demo đẹp.
- Mỗi lần cài cho 1 trường mới → thêm 1 biên bản nghiệm thu (đếm được, ảnh chụp được)
  → trực tiếp phục vụ giải **Tác động xã hội**.

## Quy tắc an toàn khi cài

1. Mật khẩu tài khoản BGH/GVCN: chỉ lưu **Bitwarden**, KHÔNG gửi Zalo/Messenger.
2. Mã bảo mật trường: in giấy đưa BGH giữ; **gỡ mọi hint demo** (chuỗi `MA-BAO-MAT-2026`
   trong prompt/placeholder) trước khi go-live thật — xem checklist mục BM-5.
3. `.env` / `.env.local` KHÔNG BAO GIỜ commit (đã có trong `.gitignore` — đừng tắt).
4. Cài xong trường mới → chạy lại `pytest` (59/59) trước khi cho HS dùng.
