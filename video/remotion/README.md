# STEG-SHIELD — Remotion (video = code)

Video dự thi dựng bằng **Remotion**: mỗi tính năng là 1 composition React — sửa số/chữ
tập trung ở `src/theme.ts`, không phải kêu lại quay dạo. Phù hợp "quay từng chức năng
sản phẩm" mà không cần diễn viên, không lệ thuộc máy quay.

## Compositions

| ID | Dài | Nội dung | Khớp kịch bản |
|---|---|---|---|
| `StegShieldIntl150s` | 2'30" | Phim dự thi quốc tế đầy đủ (7 cảnh C1–C7) | `../KICHBAN_VIDEO_QUOC_TE_150S.md` |
| `FeatureHiddenGate` | 12s | Cổng ẩn trong cổng học tập (giữ logo 3s) | Cảnh 3 |
| `FeatureStegoSend` | 15s | Mã hóa AES-256 + giấu LSB vào ảnh bài tập | Cảnh 3 |
| `FeaturePanicMode` | 8s | Ba ngón → bài Toán, 0,1 giây | Cảnh 4 |
| `FeatureDispatchEscrow` | 12s | L4 đa điểm email/SMS + Escrow tự báo Sở | Cảnh 4–5 |
| `FeatureDashboardDecode` | 15s | Sai mã khoá / đúng mã mở + XAI tô đỏ + audit | Cảnh 4 |
| `FeatureTrackingCode` | 10s | Mã truy vết XXX-XXX, tra cứu ẩn danh | Cảnh 4 |
| `FeatureNumbers` | 30s | F1 0,7453 vs 0,1541 · tests · honest metric | Cảnh 5 |

## Chạy

```bash
cd video/remotion
npm install
npm run studio          # xem trước mọi composition trong browser (localhost:3000)
npm run render:full     # xuất out/stegshield_intl_150s.mp4 (phim 150s)
npm run render:features # xuất 7 clip tính năng vào out/
```

Lần render đầu Remotion tự tải Chrome Headless Shell (~120MB) — chỉ 1 lần.

## Quy tắc nội dung (sắt)

1. Mọi CON SỐ nằm ở `src/theme.ts` (NUMBERS) — phải khớp `02_SO_CHUAN_DUY_NHAT.md`.
   Số sai ở đây = sai ở mọi clip. Sửa 1 chỗ, render lại toàn bộ.
2. Caption EN + VN lấy từ `../phu_de_quoc_te_en.srt` / `_vn.srt` — nếu đổi chữ,
   đổi cả 3 nơi (theme/scene/srt) cho khớp.
3. Các ô "POSTER/RA MẮT/DASHBOARD" trong C6 là placeholder — khi dựng bản nộp,
   phủ footage thật lên bằng editor, hoặc dùng `<OffthreadVideo>`/`<Img>` của Remotion.
4. Không nhúng dữ liệu học sinh thật. Nhãn "DEMO — dữ liệu giả lập" giữ nguyên.

## Kết hợp footage quay thật (khuyến nghị cho bản nộp)

Remotion render xong các đoạn motion-graphics; đoạn "quay màn hình thật" (theo
KICHBAN_VIDEO_QUOC_TE_150S.md C3–C4) ghép nối xen kẽ trong CapCut/Premiere:
Remotion → intro/transition/con số; footage thật → phần chứng minh sản phẩm sống.
Bản loop 30s cho gian hàng: render `FeaturePanicMode` + `FeatureStegoSend` nối nhau.
