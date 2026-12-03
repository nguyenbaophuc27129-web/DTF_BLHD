# TÀI KHOẢN DEMO — Cổng học tập THPT Dương Văn Thì (mô phỏng K12Online)

> Tài liệu nội bộ nhóm. Tài khoản này chỉ phục vụ **cổng học tập ngụy trang**
> (`cong-hoc-tap.html`) — hoàn toàn tách biệt với dữ liệu báo cáo STEG-SHIELD
> (báo cáo thật, verify, audit KHÔNG bị đụng tới).

## 1. Nguyên tắc

- **9 tài khoản cũ** giữ mật khẩu riêng (xem bảng dưới).
- **Mọi tài khoản mới** (~20 GV + ~102 HS, seed tự động lần chạy đầu) dùng mật khẩu chung: **`Dvt@2026`**
- HS đăng nhập bằng **username**; GV/BGH/GVCN đăng nhập bằng **email**; PH đăng nhập bằng **SĐT**.
- Seed idempotent (theo email) — chạy lại không nhân đôi, không hash bcrypt lại.

## 2. Tài khoản cũ (đã có từ trước — mật khẩu riêng)

| Vai | Đăng nhập | Mật khẩu | Ghi chú |
|---|---|---|---|
| Học sinh | `nguyenvanan` | `An@2026` | 11A1 |
| Học sinh | `tran_thi_binh` | `Binh@2026` | 11A1 |
| Học sinh | `le_bao_chau` | `Chau@2026` | 10A4 |
| Phụ huynh | `0912345678` | `Phuhuynh@2026` | SĐT đăng nhập |
| GVCN 10A1 | `gv10a1@duongvanthi.edu.vn` | `Gvcn@2026` | Cô Nguyễn Thu Trang |
| GVCN 11A3 | `gv11a3@duongvanthi.edu.vn` | `Gvcn@2026` | Thầy Trần Hoàng Nam |
| BGH | `bgh@duongvanthi.edu.vn` | `Bgh@2026` | Thầy Lê Văn Hùng (Hiệu Trưởng) |
| Tổ Tư vấn Tâm lý (TTL) | `tuvan@duongvanthi.edu.vn` | `Tuvan@2026` | Nhận điều phối Cấp 2/3 (feedback góp ý Phó Hiệu trưởng) |
| Sở GD&ĐT | `sogddt@hcm.edu.vn` | `SoGDDT@2026` | Chỉ xem bảng giám sát tổng hợp liên trường, không xem phiếu lẻ |
| Admin hệ thống | `admin@stegshield.edu.vn` | `Admin@2026` | SUPER_ADMIN |

## 3. BGH + 6 GVCN (mới — mật khẩu `Dvt@2026`)

| Vai | Email | Mật khẩu |
|---|---|---|
| BGH | `bgh@duongvanthi.edu.vn` | `Bgh@2026` (cũ) |
| GVCN 10A1 | `gv10a1@duongvanthi.edu.vn` | `Gvcn@2026` (cũ) |
| GVCN 10A2 | `gv10a2@duongvanthi.edu.vn` | `Dvt@2026` |
| GVCN 11A1 | `gv11a1@duongvanthi.edu.vn` | `Dvt@2026` |
| GVCN 11A3 | `gv11a3@duongvanthi.edu.vn` | `Gvcn@2026` (cũ) |
| GVCN 12A1 | `gv12a1@duongvanthi.edu.vn` | `Dvt@2026` |
| GVCN 12A2 | `gv12a2@duongvanthi.edu.vn` | `Dvt@2026` |

## 4. GV bộ môn — 14 người (mới — mật khẩu `Dvt@2026`)

| Môn | Email | Họ tên |
|---|---|---|
| Toán | `nguyen_thi_hang@duongvanthi.edu.vn` | Cô Nguyễn Thị Hằng |
| Ngữ văn | `trinh_van_cuong@duongvanthi.edu.vn` | Thầy Trịnh Văn Cường |
| Tiếng Anh | `pham_minh_anh@duongvanthi.edu.vn` | Cô Phạm Minh Anh |
| Vật lý | `vu_duc_thinh@duongvanthi.edu.vn` | Thầy Vũ Đức Thịnh |
| Hóa học | `lam_thi_thanh_huong@duongvanthi.edu.vn` | Cô Lâm Thị Thanh Hương |
| Sinh học | `bui_ngoc_diep@duongvanthi.edu.vn` | Cô Bùi Ngọc Diệp |
| Lịch sử | `dinh_van_tuan@duongvanthi.edu.vn` | Thầy Đinh Văn Tuấn |
| Địa lý | `ho_thi_bich_ngoc@duongvanthi.edu.vn` | Cô Hồ Thị Bích Ngọc |
| GDCD | `le_trung_kien@duongvanthi.edu.vn` | Thầy Lê Trung Kiên |
| Tin học | `huynh_minh_tri@duongvanthi.edu.vn` | Thầy Huỳnh Minh Trí |
| Thể dục | `tran_quoc_bao@duongvanthi.edu.vn` | Thầy Trần Quốc Bảo |
| Công nghệ | `mai_van_son@duongvanthi.edu.vn` | Thầy Mai Văn Sơn |
| Âm nhạc | `duong_thu_ha@duongvanthi.edu.vn` | Cô Dương Thu Hà |
| Mỹ thuật | `truong_hai_yen@duongvanthi.edu.vn` | Cô Trương Hải Yến |

GV bộ môn đăng nhập → **cổng học tập** (`cong-hoc-tap.html`, chế độ giáo viên:
đăng/sửa/xóa bài). GV bộ môn KHÔNG có quyền vào console STEG; chỉ GVCN có link
"Công cụ" trong cổng để sang `giao-vien.html` (BGH cấp/thu hồi qua phân quyền).

## 5. Học sinh theo lớp (mới — mật khẩu chung `Dvt@2026`)

Email quy ước: `{username}@hs.duongvanthi.edu.vn` (đăng nhập chỉ cần **username**).
Username sinh từ slug tên (bỏ dấu, `đ→d`), tự dedupe với tài khoản cũ và trong batch
(vd `tran_quoc_bao2` do trùng tên GV Thể dục).

### Lớp 10A1 (17 HS)

| Username | Họ và tên |
|---|---|
| `nguyen_minh_khang` | Nguyễn Minh Khang |
| `do_trong_nghia` | Đỗ Trọng Nghĩa |
| `phan_van_loc` | Phan Văn Lộc |
| `tran_le_my_duyen` | Trần Lê Mỹ Duyên |
| `hoang_thuy_linh` | Hoàng Thùy Linh |
| `tran_quoc_bao2` | Trần Quốc Bảo |
| `ngo_minh_quan` | Ngô Minh Quân |
| `nguyen_thi_tra_my` | Nguyễn Thị Trà My |
| `do_huy_hoang` | Đỗ Huy Hoàng |
| `phan_thanh_binh` | Phan Thanh Bình |
| `bui_thanh_tam` | Bùi Thanh Tâm |
| `huynh_ngoc_tram` | Huỳnh Ngọc Trâm |
| `vu_thu_ha` | Vũ Thu Hà |
| `dang_quoc_cuong` | Đặng Quốc Cường |
| `pham_anh_khoa` | Phạm Anh Khoa |
| `duong_tri_dung` | Dương Trí Dũng |
| `le_thi_quynh_nhu` | Lê Thị Quỳnh Như |

### Lớp 10A2 (17 HS)

| Username | Họ và tên |
|---|---|
| `tran_thi_mai_linh` | Trần Thị Mai Linh |
| `ngo_thi_yen_nhi` | Ngô Thị Yến Nhi |
| `nguyen_bao_tram` | Nguyễn Bảo Trâm |
| `pham_nhat_tan` | Phạm Nhật Tân |
| `duong_van_thai` | Dương Văn Thái |
| `le_thi_bich_phuong` | Lê Thị Bích Phượng |
| `hoang_le_bao_ngoc` | Hoàng Lê Bảo Ngọc |
| `tran_van_hieu` | Trần Văn Hiếu |
| `ngo_thao_vy` | Ngô Thảo Vy |
| `nguyen_khanh_ha` | Nguyễn Khánh Hà |
| `do_nhat_ha` | Đỗ Nhật Hà |
| `phan_van_hai` | Phan Văn Hải |
| `bui_quang_trung` | Bùi Quang Trung |
| `huynh_thi_cat_tien` | Huỳnh Thị Cát Tiên |
| `vu_thanh_hai` | Vũ Thanh Hải |
| `dang_minh_thu` | Đặng Minh Thư |
| `pham_van_khanh` | Phạm Vân Khánh |

### Lớp 11A1 (17 HS)

| Username | Họ và tên |
|---|---|
| `le_hoang_phuc` | Lê Hoàng Phúc |
| `hoang_gia_huy` | Hoàng Gia Huy |
| `lam_chi_cuong` | Lâm Chí Cường |
| `vo_thi_hong_phuc` | Võ Thị Hồng Phúc |
| `dang_thi_nhien` | Đặng Thị Nhiên |
| `pham_truong_an` | Phạm Trường An |
| `duong_truc_ly` | Dương Trúc Ly |
| `le_khanh_vy` | Lê Khánh Vy |
| `hoang_viet_anh` | Hoàng Việt Anh |
| `tran_hao_nam` | Trần Hạo Nam |
| `ngo_quoc_hung` | Ngô Quốc Hưng |
| `nguyen_tuan_kiet` | Nguyễn Tuấn Kiệt |
| `do_thi_quynh_anh` | Đỗ Thị Quỳnh Anh |
| `phan_dang_long` | Phan Đăng Long |
| `bui_thanh_khang` | Bùi Thanh Khang |
| `huynh_hai_dang` | Huỳnh Hải Đăng |
| `vu_nhat_quan` | Vũ Nhật Quân |

### Lớp 11A3 (17 HS)

| Username | Họ và tên |
|---|---|
| `pham_thu_thao` | Phạm Thu Thảo |
| `duong_thi_thanh_hang` | Dương Thị Thanh Hằng |
| `truong_thi_kim_ngan` | Trương Thị Kim Ngân |
| `bui_van_duong` | Bùi Văn Dương |
| `huynh_van_tai` | Huỳnh Văn Tài |
| `vu_thanh_truc` | Vũ Thanh Trúc |
| `dang_nhat_minh` | Đặng Nhật Minh |
| `pham_gia_han` | Phạm Gia Hân |
| `duong_khanh_linh` | Dương Khánh Linh |
| `le_thu_trang` | Lê Thu Trang |
| `hoang_thi_thu_thuy` | Hoàng Thị Thu Thủy |
| `tran_anh_tu` | Trần Anh Tú |
| `ngo_minh_triet` | Ngô Minh Triết |
| `nguyen_tien_dung` | Nguyễn Tiến Dũng |
| `do_trung_hieu` | Đỗ Trung Hiếu |
| `phan_thao_chi` | Phan Thảo Chi |
| `bui_huu_phuc` | Bùi Hữu Phúc |

### Lớp 12A1 (17 HS)

| Username | Họ và tên |
|---|---|
| `vu_dinh_khoa` | Vũ Đình Khoa |
| `dang_quang_vinh` | Đặng Quang Vinh |
| `ho_minh_duc` | Hồ Minh Đức |
| `do_ngoc_diep` | Đỗ Ngọc Diệp |
| `phan_thi_tuong_vi` | Phan Thị Tường Vi |
| `bui_dang_khoa` | Bùi Đăng Khoa |
| `huynh_thi_anh_duong` | Huỳnh Thị Ánh Dương |
| `vu_huu_cuong` | Vũ Hữu Cường |
| `dang_minh_quan` | Đặng Minh Quân |
| `pham_van_dat` | Phạm Văn Đạt |
| `duong_dinh_khanh` | Dương Đình Khánh |
| `le_van_long` | Lê Văn Long |
| `hoang_bao_tran` | Hoàng Bảo Trân |
| `tran_van_anh` | Trần Vân Anh |
| `ngo_quang_huy` | Ngô Quang Huy |
| `nguyen_xuan_truong` | Nguyễn Xuân Trường |
| `do_nhat_quang` | Đỗ Nhật Quang |

### Lớp 12A2 (17 HS)

| Username | Họ và tên |
|---|---|
| `bui_ngoc_anh` | Bùi Ngọc Ánh |
| `huynh_nhu_y` | Huỳnh Như Ý |
| `nguyen_thanh_tung` | Nguyễn Thanh Tùng |
| `ngo_gia_bao` | Ngô Gia Bảo |
| `nguyen_hoang_son` | Nguyễn Hoàng Sơn |
| `do_thi_phuong_anh` | Đỗ Thị Phương Anh |
| `phan_dinh_tung` | Phan Đình Tùng |
| `bui_mai_chi` | Bùi Mai Chi |
| `huynh_tan_phat` | Huỳnh Tấn Phát |
| `vu_thi_hong_nhung` | Vũ Thị Hồng Nhung |
| `dang_thuy_dung` | Đặng Thùy Dung |
| `pham_khanh_duy` | Phạm Khánh Duy |
| `duong_thi_xuan_quynh` | Dương Thị Xuân Quỳnh |
| `le_minh_tri` | Lê Minh Trí |
| `hoang_kim_ngan` | Hoàng Kim Ngân |
| `tran_huu_phuoc` | Trần Hữu Phước |
| `ngo_tuong_vi` | Ngô Tường Vi |


## 6. Kịch bản demo 3 tài khoản (3 phút)

1. **GV đăng bài** — đăng nhập `huynh_minh_tri@duongvanthi.edu.vn` / `Dvt@2026`
   (Cán bộ → preset "GV Tin học") → banner "Chế độ giáo viên" → "+ Thêm bài"
   → Bài tập · lớp 11A3 · tiêu đề tùy ý → Đăng bài.
2. **HS xem** — đăng nhập `pham_thu_thao` / `Dvt@2026` (Học sinh → preset "HS 11A3")
   → thấy bài mới có chip hạn nộp trong "Bài tập về nhà"; KHÔNG thấy bài đích 10A1
   (chỉ thấy bài "Toàn trường" + bài lớp mình).
3. **Phụ huynh xem thông báo** — đăng nhập `0912345678` / `Phuhuynh@2026`
   (Phụ huynh) → mục "Thông báo từ trường" chỉ hiện THONG_BAO (backend lọc sẵn).

Fallback: tắt backend → reload cổng → vẫn render từ dữ liệu tĩnh, không vỡ trang.

## 7. Lưu ý kỹ thuật

- **Lần chạy đầu** server seed ~120 tài khoản → ~120 lượt bcrypt → mất **20–40 giây**
  (log bình thường, chỉ xảy ra 1 lần; lần sau bỏ qua vì idempotent theo email).
- Seed nội dung 18 bài (bài giảng/bài tập/học liệu/thông báo, ngày đăng rải 0–28 ngày)
  chỉ chạy khi bảng `posts` của trường còn rỗng.
- **Cổng ẩn (báo cáo STEG) giữ nguyên 100%**: hover thẻ bài tập 10s, giữ "Nộp bài" 3s,
  giữ logo/avatar 2s, `#nop-bai`, Ctrl+Shift+X / Escape — không thay đổi gì.
- Dữ liệu hiển thị trong cổng là **nội dung ngụy trang**; số liệu báo cáo thực nghiệm
  lấy từ Supabase (không seed giả cho dashboard/verify).
