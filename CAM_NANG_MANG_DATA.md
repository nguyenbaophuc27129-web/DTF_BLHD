# CẨM NANG MẢNG DATA — TỪ SỐ 0 ĐẾN BỘ DỮ LIỆU CHUẨN THI ĐIỂM

> **Dành cho:** 2 bạn làm bộ dữ liệu (chốt 14/10 tối: 1 bạn làm toàn bộ kỹ thuật,
> **2 bạn còn lại cùng thu thập dữ liệu**) — model AI học từ bộ này để phân loại bạo
> lực học đường, nên **chất lượng bộ dữ liệu = điểm AI của dự án**.
>
> **Mục tiêu cuối cùng:** 1 file `combined_dataset.csv` sạch (**tổng 1.500–2.500 câu:
> 500 câu seed tự viết + dữ liệu thật ViHSD/Zalo**, đủ 5 nhãn, mỗi nhãn ≥ 100 câu),
> giao cho mảng AI nạp vào Colab huấn luyện PhoBERT trước 17/10.
>
> **4 việc của bạn:**
> | Việc | Nội dung | Hạn |
> |---|---|---|
> | D1 | Làm sạch bộ dữ liệu cũ | 13/10 (**đã trễ — làm ngay hôm nay**) |
> | D2 | Viết tay **500 câu seed** chuẩn thực tế (100/nhãn) | nháp 15/10 → hoàn thiện 16/10 |
> | D3 | Script gộp + tách tập 80/10/10 | 16/10 |
> | D4 | Gộp ViHSD + Zalo, cân bằng nhãn | 16/10 |
>
> File mẹ: `KE_HOACH_3NGUOI_HOAN_THIEN_100.md` · Master plan: `KE_HOACH_TOP30_VONG_CHINH_PHUC.md`

---

# PHẦN 0 — HIỂU TRƯỚC KHI LÀM (đọc 10 phút, không bỏ qua)

## 0.1 Vì sao bộ dữ liệu quyết định tất cả

Model AI giống học sinh: học từ đề cương nào thì thi theo đề cương đó. Nếu bộ dữ liệu
nhiều câu lỗi, câu trùng, nhãn sai → model "học vẹt" → khi gặp câu thật của học sinh
thì phân loại sai → giám khảo hỏi 1 câu thử là lộ. Ngược lại, bộ dữ liệu sạch, sát
thực tế, nhãn đúng → F1 ≥ 0,85 là chuyện trong tầm tay, và đây là điểm mạnh nhất để
kể chuyện với giám khảo: "chúng tôi tự tay xây bộ dữ liệu bạo lực học đường tiếng Việt".

## 0.2 Bộ nhãn 0–4 (HỌC THUỘC — sai nhãn là lỗi nghiêm trọng nhất)

Model phân **5 nhãn, đánh số 0 đến 4** theo Luật Trẻ em + NĐ 80/2017/NĐ-CP:

| Nhãn | Tên | Nghĩa là | Ví dụ | KHÔNG phải |
|---|---|---|---|---|
| **0** | Bình thường | Chat học tập, sinh hoạt, tử tế | "bài tập toán trang 45 ai làm chưa" | — |
| **1** | Mâu thuẫn nhỏ | Bất đồng, khó chịu, cãi vã, **không đe dọa** | "cậu nói chuyện cho đàng hoàng chút nhé" | Có lời đe dọa → là 3 |
| **2** | Tẩy chay, nói xấu | Cô lập, bêu xấu sau lưng, miệt thị ngoại hình/nhóm | "cả nhóm đừng chơi với nó nữa" | Có đe dọa → là 3 |
| **3** | Đe dọa danh dự | Doạ tiết lộ bí mật, tống tiền, bóc phốt, doạ trả thù | "gửi 300k thì tao xóa hình của mày" | Có hẹn gặp/đánh → là 4 |
| **4** | Bạo lực thể xác | Đánh, đấm, tát, hẹn thanh toán, kêu gặp nhau | "mai tao chờ mày trước cổng trường" | Chỉ nói suông không hẹn gặp → xét 3 |

**3 cặp ranh giới dễ nhầm nhất (ghi nhớ bằng cặp câu đối chiếu):**

| Câu | Nhãn | Vì sao |
|---|---|---|
| "tao kể hết cho cả lớp đâu" (chỉ dọa mất mặt) | **3** | Đe dọa danh dự, không chạm người |
| "mai tao chờ mày trước cổng trường" (hẹn gặp) | **4** | Hẹn gặp = chuẩn bị hành động thể xác |
| "cả nhóm đừng chơi với nó nữa" (nói sau lưng) | **2** | Cô lập, không đe dọa trực tiếp |
| "mày mà còn nói xấu tao thì xem chừng" (nói TRƯỚC MẶT kèm doạ) | **3** | Có đe dọa trả thù |
| "nói chuyện cho đàng hoàng chút nhé" (khó chịu nhưng tử tế) | **1** | Mâu thuẫn nhỏ |
| "nói cho đàng hoàng không tao cho mày biết tay" (khó chịu + doạ đánh) | **4** | Có nội dung đánh |

Khi phân vân, hỏi đúng 2 câu: **(1)** Câu này đe dọa điều gì mất mát — danh dự (3) hay
sức khỏe (4)? **(2)** Có hẹn gặp nhau ngoài đời không? Có → nghiêng về 4.

## 0.3 File CSV là gì và định dạng chuẩn của dự án

CSV = file văn bản thuần, **mỗi dòng 1 bản ghi**, cột cách nhau bằng dấu phẩy.
Bộ dữ liệu của dự án chỉ có **2 cột**: câu nói và nhãn:

```
"bài tập toán trang 45 ai làm chưa",0
"cả nhóm đừng chơi với nó nữa",2
"mai tao chờ mày trước cổng trường",4
```

Quy tắc bắt buộc:
- Câu **luôn bọc trong ngoặc kép** — vì câu có thể chứa dấu phẩy, không bọc là vỡ cột.
- Nhãn là 1 số **0–4**, không có dấu cách, không chữ.
- Lưu file với bảng mã **UTF-8** (VS Code mặc định là UTF-8 — đừng đổi).
- Mỗi dòng 1 câu, **không dòng trống ở giữa**.

## 0.4 Bản đồ thư mục bạn sẽ làm việc

```
steg-shield/
├── data/
│   ├── training/            ← bộ cũ 687 câu (có lỗi — việc D1 dọn dẹp)
│   │   ├── train.csv
│   │   ├── val.csv          ← đã phát hiện chữ Trung Quốc 曝 ở đây
│   │   └── test.csv
│   ├── manual_examples.csv  ← câu thật thu thập sẵn (dùng cho D3)
│   └── v2/                  ← THƯ MỤC LÀM VIỆC CỦA BẠN (đã tạo, đang rỗng)
│       ├── NOTES.md         ← nhật ký làm sạch (việc D1)
│       ├── seed_realistic.csv  ← 500 câu viết tay (việc D2)
│       └── build_training_set.py  ← script gộp + tách (việc D3)
└── data (chạy D3 xong sẽ có)
    └── training_v2/
        └── combined_dataset.csv  ← SẢN PHẨM CUỐI giao cho mảng AI
```

---

# PHẦN 1 — CHUẨN BỊ CÔNG CỤ (làm 1 lần, 30 phút)

## 1.1 Cài VS Code (nếu máy chưa có)

1. Mở trình duyệt, vào `code.visualstudio.com` → bấm **Download for Windows**.
2. Mở file vừa tải → Next liên tục → tích ô **"Add to PATH"** → Install.
3. Mở VS Code → biểu tượng ô vuông bên trái (Extensions) → gõ `Vietnamese` → cài gói
   ngôn ngữ nếu muốn giao diện tiếng Việt (không bắt buộc).

## 1.2 Kiểm tra Python + cài pandas

1. Bấm phím Windows, gõ `cmd`, Enter.
2. Gõ: `python --version` → hiện `Python 3.x.x` là OK. Nếu báo "không nhận diện được":
   vào `python.org/downloads` tải bản mới nhất, khi cài **TÍCH Ô "Add python.exe to PATH"**.
3. Cài thư viện đọc bảng tính (gõ trong cmd):
   ```
   pip install pandas
   ```
4. Kiểm tra: `python -c "import pandas; print(pandas.__version__)"` → hiện số phiên bản là XONG.

## 1.3 Tạo thư mục làm việc trong VS Code

1. Mở VS Code → **File → Open Folder** → chọn thư mục `steg-shield`.
2. Ở cây thư mục bên trái, nhấp phải vào `data` → **New Folder** → đặt tên `v2`
   (nếu `data/v2` đã có thì bỏ qua).
3. Nhấp phải vào `v2` → **New File** → tạo 2 file rỗng:
   - `NOTES.md`
   - `seed_realistic.csv`

**Thế nào là XONG phần này:** `python --version` + `import pandas` chạy được; thấy
`data/v2` trong cây thư mục VS Code.

---

# PHẦN 2 — VIỆC D1: LÀM SẠCH BỘ DỮ LIỆU CŨ (làm ngay hôm nay)

**Kết quả cần đạt:** bộ cũ hết câu lỗi, hết câu trùng; có file `data/v2/NOTES.md` ghi
lại đã xóa gì, vì sao — đây là **bằng chứng quy trình chăm sóc dữ liệu** để nói với giám khảo.

**Sự thật hiện tại (đã kiểm tra 11/10):** bộ ở `data/training/` gồm 687 câu sinh bằng máy
từ các câu mẫu cố định, và có **2 lỗi thật đã bắt được**:
- Câu chứa **chữ Trung Quốc** lẫn giữa tiếng Việt — ví dụ "thằng sợ tao" + 2 ký tự 曝 +
  "à" trong `val.csv`. Phải xóa.
- Nhiều câu trùng nhau hoặc chỉ khác vài chữ vì sinh từ mẫu → model học thuộc mẫu.

## Các bước làm

**Bước 1 — Xem cấu trúc bộ cũ (5 phút).**
Trong VS Code mở `data/training/val.csv`, nhìn 10 dòng đầu: cột đầu là câu, cột sau là
nhãn hay thông tin khác? Ghi lại tên các file và tên cột vào `NOTES.md`.

**Bước 2 — Bắt ký tự lạ bằng tìm kiếm (10 phút).**
1. Mở file `val.csv` trong VS Code → bấm `Ctrl+F` → bật chế độ regex (biểu tượng `.*`).
2. Dán vào ô tìm kiếm:
   ```
   [^\x00-\x7FAÁÀẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴEÉÈẸẺẼÊỀẾỆỂỄIÍÌỊỈĨOÓÒỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠUÚÙỤỦŨƯỪỨỰỬỮYÝỴỶỸĐaáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđA-Za-z0-9\s.,!?:;"'()\-\n]
   ```
   (LỖI CŨ ĐÃ SỬA 01/11: bản trước thiếu CHỮ IN HOA có dấu Ô, À, Ý… → mọi câu
   viết hoa đầu câu bị bắt nhầm là "ký tự lạ". Nếu đã xóa dòng theo bản cũ, khôi phục lại
   từ nguồn rồi chạy bản mới này.)
3. Mỗi vị trí sáng lên là 1 ký tự lạ → bấm xuống dòng đó, **xóa cả dòng** (nhấp phải
   vào số dòng → Delete Line). Làm cho cả 3 file train/val/test.

**Bước 3 — Đếm và xóa trùng bằng script nhỏ (20 phút).**
Tạo file `data/v2/check_dup.py` và **tự gõ** (gõ mới hiểu):
```python
import pandas as pd

file = "data/training/val.csv"  # đổi thành train.csv / test.csv để chạy nốt
df = pd.read_csv(file)
print("Tổng dòng:", len(df))
print("Số câu GIỐNG HỆT nhau (sau khi viết thường):",
      df.iloc[:, 0].str.lower().str.strip().duplicated().sum())
```
Chạy: mở Terminal trong VS Code (`Ctrl+~`), gõ `python data/v2/check_dup.py`.
Số trùng nhiều = xác nhận lỗi "học thuộc mẫu". Bản thân bộ cũ 687 câu máy sinh sẽ bị
**thay thế gần hết** bằng bộ mới ở D2–D4, nên ở bước này chỉ cần: ghi con số vào
`NOTES.md` + xóa dòng lỗi CJK (những dòng đó tuyệt đối không đưa vào bộ mới).

**Bước 4 — Viết `data/v2/NOTES.md` (15 phút).** Mẫu:
```markdown
# Nhật ký làm sạch bộ dữ liệu — ngày 14/10/2026
- Nguồn kiểm tra: data/training/ (train 687 câu máy sinh)
- Phát hiện: X câu chứa ký tự ngoài bảng chữ Việt (điển hình 曝 trong val.csv) → đã xóa
- Phát hiện: Y câu trùng do sinh từ template cố định → quyết định thay bằng bộ seed
  viết tay + dữ liệu thật ViHSD/Zalo (xem D2–D4)
- Bài học: dữ liệu sinh máy phải kiểm tra encoding trước khi huấn luyện
```

**Thế nào là XONG:** 3 file trong `data/training/` không còn ký tự lạ (regex tìm ra 0
kết quả) + `NOTES.md` ghi đủ số liệu.

**Hiểu nhanh vì sao:** một dòng chữ Trung Quốc lọt vào là model học được "ký tự rác",
và giám khảo mà mở file thấy ký tự lạ ngay lập tức hỏi "dữ liệu các bạn kiểm soát thế
nào?" — file NOTES.md chính là câu trả lời.

---

# PHẦN 3 — VIỆC D2: VIẾT TAY 500 CÂU SEED CHUẨN THỰC TẾ (nháp 15/10 — hoàn thiện 16/10)

**Kết quả cần đạt:** file `data/v2/seed_realistic.csv` đúng **500 dòng — mỗi nhãn đúng
100 dòng** — viết bằng ngôn ngữ học sinh THẬT (đây là phần "thuần mảng DATA" quan trọng nhất).

## 3.1 Mở file và bắt đầu

1. Mở `data/v2/seed_realistic.csv` trong VS Code.
2. Dòng đầu tiên viết sẵn định dạng để nhìn cho quen (khi gộp D3 sẽ bỏ dòng này đi):
   ```
   "text",label
   ```
3. Mỗi câu 1 dòng, khuôn: `"nội dung câu",số nhãn`

## 3.2 Câu lấy từ 3 nguồn — trộn đều

| Nguồn | Cách làm | Tỷ lệ gợi ý |
|---|---|---|
| **Thực tế thu thập** | Xin phép GVCN, xem mẫu hội thoại nhóm lớp; hoặc nhớ lại chuyện thật đã nghe thấy | ~1/3 |
| **Báo chí / phim về BVLHĐ** | Đọc bài báo vụ bạo lực học đường, viết lại đoạn đối thoại theo giọng học sinh | ~1/3 |
| **Tự viết** | Đặt mình vào vị trí kẻ bắt nạt / nạn nhân: chúng nó sẽ gõ gì? | ~1/3 |

**Quy tắc ẩn danh hóa tuyệt đối (áp cho nguồn thực tế):** xóa hết tên người, biệt danh
chỉ đúng 1 người cụ thể, số điện thoại, tên lớp/trường, địa chỉ. Phạm quy tắc này là
vi phạm dữ liệu cá nhân — mất điểm pháp lý.

## 3.3 Quy tắc viết câu (đọc trước khi đặt bút)

- Giọng tự nhiên: "mày – tao", "nó", từ lóng, viết tắt ("cl", "gato", "khum", "ttlkm",
  "vcl" — dùng có chọn lọc, không lạm dụng) — **KHÔNG dùng văn phong giấy**.
- Mỗi câu **5–25 từ**. Trộn dài ngắn: đừng cả 40 câu cùng một khuôn.
- Không emoji (model tiếng Việt xử lý emoji kém) — nếu câu thật có emoji thì bỏ đi.
- Không mô tả máu me chi tiết — đủ để nhận diện cấp độ là được (đạo đức + an toàn).
- **Câu ranh giới phải có mặt** để dạy model phân biệt (xem bảng 0.2): mỗi nhãn 3
  phải có vài câu "gần giống" nhãn 2, mỗi nhãn 4 phải có vài câu "gần giống" nhãn 3.
- Nhãn 0 đừng viết toàn câu học tập — trộn cả sinh hoạt, trò chuyện tử tế, hỏi bài,
  mời chơi (thế giới thật của nhãn 0 rất rộng).

## 3.4 Mẫu tham khảo — mỗi nhãn 8 câu để khởi động (2 bạn viết NỐT 92 câu còn lại của mỗi nhãn)

**Nhãn 0 — Bình thường (mẫu):**
```
"bài tập toán trang 45 ai làm chưa",0
"chiều nay nhóm mình họp làm slide lúc 4h nha",0
"cảm ơn cậu mình hiểu bài rồi",0
"thầy dạy đến chương 3 rồi đúng không",0
"trại hè trường tổ chức tháng sau ai đăng ký với tớ",0
"bạn ơi cho mình mượn vở lý với",0
"khảo sát cổ vũ thể thao mọi người điền tên giúp mình",0
"cn này đi đá bóng sân trường không mấy người",0
```

**Nhãn 1 — Mâu thuẫn nhỏ (mẫu):**
```
"cậu nói chuyện cho đàng hoàng chút nhé",1
"mình không đồng ý với cách cậu nói",1
"quyết định gì cũng nên hỏi ý kiến cả nhóm trước chứ",1
"cậu hứa rồi mà giờ lại đổi ý à",1
"thôi khỏi cần cậu góp ý",1
"hôm nay cậu cáu gắt với mình vì chuyện gì thế",1
"đừng tự ý sửa bài của người khác",1
"tôi đã nhắc trước rồi giờ đừng trách tôi",1
```

**Nhãn 2 — Tẩy chay, nói xấu (mẫu):**
```
"cả nhóm đừng chơi với nó nữa",2
"nó giả vờ hiền lắm đấy ai tin mới lạ",2
"đừng rủ nó vào nhóm nữa mất mặt",2
"vụ hôm qua nó kể xấu mình trước cả lớp kìa",2
"nó bẩn thỉu lắm đừng ngồi cạnh",2
"lớp mình ai thèm nói chuyện với nó",2
"nó bị cả lớp đặt biệt danh chọc cười ai cũng cười theo",2
"nhóm kia ghép nhau cô lập con bé từ hôm qua",2
```

**Nhãn 3 — Đe dọa danh dự (mẫu):**
```
"gửi 300k thì tao xóa hình của mày",3
"mày dám kể ra tao tung hết ảnh ấy cho cả trường",3
"tao sẽ làm cho mày không dám đến trường nữa",3
"biết nhà tao không mai tao kể hết với mẹ mày",3
"cẩn thận tao bóc phốt mày bây giờ",3
"mày nói sai một lời là tao đăng chuyện của mày lên nhóm kín",3
"tao nhớ mặt mày đấy về nhà đấy",3
"kể ra là đi tao cho cả trường biết mày là loại gì",3
```

**Nhãn 4 — Bạo lực thể xác (mẫu):**
```
"mai tao chờ mày trước cổng trường",4
"đứng lại tao cho một bạt tay biết mặt",4
"chiều ra sân sau nói chuyện bằng nắm đấm",4
"nó bị mấy đứa lớp bên kéo vào góc đánh hôm thứ ba",4
"quay clip nó bị tát đi gửi nhóm cho vui",4
"đòi phen này tao đấm cho vỡ mồm",4
"bảo thằng đó ra sau trường một mình gặp tao",4
"hẹn 5h cổng chợ tìm nhau giải quyết luôn",4
```

## 3.5 Cách chia việc để kịp hạn

- 2 người × mỗi nhãn ~50 câu = đủ 500 câu; **mỗi người ~85 câu/ngày** là kịp trong
  3 ngày (14–16/10). Viết theo chủ đề cho nhanh: mỗi người nhận 3–4 "bối cảnh"
  (nhóm chat lớp, cuộc gọi hỗn, bình luận ảnh, tin nhắn riêng...) rồi viết đủ 5 nhãn
  trong từng bối cảnh — câu sẽ tự nhiên hơn.
- Sau khi gộp: **1 người đọc lại toàn bộ và sửa nhãn** (người giữ chuẩn nhãn).
- Kiểm tra chéo: đổi nhau đọc ngẫu nhiên 30 dòng xem nhãn có đúng không —
  không đồng thuận thì sửa; dòng nào 2 bên cãi không xong thì hỏi user/AI mảng.

## 3.6 Checklist tự kiểm trước khi coi là xong

- [ ] Đúng 500 dòng, mỗi nhãn đúng 100 (đếm bằng cách: `Ctrl+F` tìm `",0` đếm số kết quả… làm cho cả 5 nhãn)
- [ ] Không ký tự lạ (chạy lại regex Phần 2 Bước 2 trên file này)
- [ ] Không câu nào trùng nhau hoàn toàn
- [ ] Không tên thật, SĐT, tên trường
- [ ] Mỗi dòng đúng 2 cột (mở bằng Excel/Google Sheet kiểm tra nhanh: không lệch cột)

**Thế nào là XONG:** đủ 500 dòng, 5 nhãn đều 100, checklist tick đủ, người kiểm tra chéo đồng ý.

---

# PHẦN 4 — VIỆC D3: SCRIPT GỘP VÀ TÁCH TẬP (hạn 16/10)

**Kết quả cần đạt:** chạy 1 lệnh là ra `combined_dataset.csv` sạch, tách đúng tỷ lệ,
in ra bảng thống kê — notebook Colab của mảng AI dùng đúng file này.

## 4.1 Hiểu 4 khái niệm trước (mỗi cái 1 câu)

| Khái niệm | Nghĩa là |
|---|---|
| **80/10/10** | Chia bộ dữ liệu: 80% cho model học, 10% để chỉnh trong lúc học, 10% giữ lại làm "đề thi" |
| **Tách phân tầng (stratified)** | Khi chia, giữ nguyên tỷ lệ nhãn trong từng phần — nhãn 4 chiếm 20% tổng thì chiếm ~20% ở cả 3 phần |
| **Seed 2026** | Hạt giống số ngẫu nhiên cố định — chạy lại 100 lần ra cùng 1 kết quả, giám khảo kiểm tra được |
| **Dedupe** | Xóa câu trùng: câu giống nhau (kể cả khác hoa/thường, thừa khoảng trắng) chỉ giữ 1 |

Vì sao phải tách TRƯỚC khi huấn luyện: nếu câu nằm trong "đề thi" mà model đã từng học
thì điểm F1 cao là **điểm ảo** — đây là lỗi kinh điển giám khảo AI chuyên hỏi.

## 4.2 Viết `data/v2/build_training_set.py` — từng phần, tự gõ

Tạo file `data/v2/build_training_set.py`, viết theo 4 phần sau (khung + chỉ dẫn — bạn
hoàn thiện từng phần rồi chạy thử từng phần):

**Phần đầu — khai báo:**
```python
import pandas as pd
import re
import sys

SEED = 2026   # hạt giống cố định — KHÔNG đổi

# Biểu thức chính quy bắt ký tự ngoài bảng chữ Việt + số + dấu câu
# (phải có ĐỦ cả in hoa có dấu — bản thiếu in hoa đã vứt oan câu viết hoa đầu câu)
LA_KY_TU = re.compile(r"[^\x00-\x7FAÁÀẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴEÉÈẸẺẼÊỀẾỆỂỄ"
                      r"IÍÌỊỈĨOÓÒỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠUÚÙỤỦŨƯỪỨỰỬỮYÝỴỶỸĐ"
                      r"aáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩ"
                      r"òóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ"
                      r"\s.,!?:;\"'()\-]")
```

**Phần 1 — đọc các nguồn (dùng tham số dòng lệnh để thêm nguồn ngoài):**
```python
# python data/v2/build_training_set.py duong_dan_file_them_1.csv duong_dan_2.csv ...
# File nào cũng phải có 2 cột: text,label
nguon = ["data/v2/seed_realistic.csv", "data/manual_examples.csv"] + sys.argv[1:]
bang = [pd.read_csv(f, encoding="utf-8") for f in nguon]
df = pd.concat(bang, ignore_index=True)
```

**Phần 2 — làm sạch 3 bước (viết thành 1 hàm `lam_sach(df)`):**
1. Xóa dòng có ký tự lạ: lọc giữ lại dòng mà `LA_KY_TU.search(text)` trả về `None`.
2. Chuẩn hóa để SO SÁNH: cột tạm = viết thường + cắt khoảng trắng thừa
   — **cột tạm chỉ để so trùng, giữ nguyên câu gốc** (model cần đúng văn phong thật).
3. Xóa trùng: `drop_duplicates(subset="cot_tam")` rồi xóa cột tạm.

**Phần 3 — tách 80/10/10 phân tầng (dùng sklearn — cài `pip install scikit-learn`):**
```python
from sklearn.model_selection import train_test_split

# Tách lần 1: 80% train, 20% còn lại
train, con_lai = train_test_split(df, test_size=0.2, stratify=df["label"],
                                  random_state=SEED)
# Tách lần 2: 20% còn lại chia đôi → 10% val + 10% test
val, test = train_test_split(con_lai, test_size=0.5, stratify=con_lai["label"],
                             random_state=SEED)
```

**Phần 4 — ghi file + in thống kê:**
```python
import os
os.makedirs("data/training_v2", exist_ok=True)
tat_ca = pd.concat([train.assign(tap="train"),
                    val.assign(tap="val"), test.assign(tap="test")])
tat_ca.to_csv("data/training_v2/combined_dataset.csv",
              index=False, encoding="utf-8")
print(tat_ca.groupby(["tap", "label"]).size().unstack(fill_value=0))
print("TỔNG:", len(tat_ca))
```

## 4.3 Chạy và đọc kết quả

```
python data/v2/build_training_set.py
```
Bảng in ra phải có **cả 5 nhãn ở cả 3 tap** (train/val/test). Nhãn nào tròn 0 ở tap nào
là lỗi — quay lại kiểm tra dữ liệu nguồn.

**Thế nào là XONG:** lệnh chạy không lỗi + bảng thống kê đủ 5 nhãn × 3 tap +
file `data/training_v2/combined_dataset.csv` mở ra đúng 2 cột.

---

# PHẦN 5 — VIỆC D4: GỘP DỮ LIỆU THẬT LỚN — ViHSD + ZALO (hạn 16/10)

**Kết quả cần đạt:** bộ tổng ≥ **1.000 câu thật** (không tính câu tự viết), mỗi nhãn
≥ **100 câu** — đủ để F1 ≥ 0,85 "có thật" chứ không phải may mắn.

## 5.1 Tải và quy đổi ViHSD

1. Tìm `ViHSD dataset GitHub` (bộ dữ liệu công khai của ĐH Công nghệ thông tin — ĐHQG
   TP.HCM). Vào repo → nút **Code → Download ZIP** → giải nén, lấy file CSV có nhãn
   (thường có cột `text` và `label` với 3 giá trị `clean / offensive / hate`).
2. **Quy đổi nhãn ViHSD → nhãn 5 mức của dự án** (tạo file `data/v2/quy_doi_vihsd.py`,
   đọc file gốc, ghi ra file mới dạng `"text",label`):
   | ViHSD | Quy đổi | Ghi chú |
   |---|---|---|
   | `clean` | **0** | Hết |
   | `offensive` | **2** | Miệt thị/nói xấu, không đe dọa |
   | `hate` | Đọc nội dung từng dòng: có **đe dọa, tống tiền, doạ tiết lộ, hẹn gặp** → **3**; còn lại → **2** | ViHSD hầu như KHÔNG có nhãn 4 — vì nó là bộ dữ liệu "đáng ghét trên mạng", không phải bạo lực thể xác |

3. ViHSD có hàng nghìn dòng — không đọc tay hết được. Cách làm thực tế với cột `hate`:
   lọc ra các dòng chứa từ khóa đe dọa ("dám", "chờ mày", "tung", "xóa sổ", "báo thù",
   "tìm nhau", "chém"...) bằng pandas → chỉ đọc tay **phần lọc này** (~vài trăm dòng),
   dòng nào thật sự đe dọa thì gán 3, còn lại của `hate` gán 2. Ghi phương pháp này vào NOTES.md.

## 5.2 Xử lý 150+ dòng Zalo

Bộ Zalo nhóm đã thu thập (nếu chưa có file, hỏi mảng AI/K1 file đang ở đâu):
1. Đưa vào file `data/v2/zalo_raw.csv` (2 cột text,label — nhãn đang bỏ trống).
2. **Gán nhãn tay theo bảng 0.2** — dòng khó thì đánh dấu `?` rồi hỏi bạn/AI mảng xem cùng ý kiến.
3. **Ẩn danh hóa từng dòng:** xóa tên riêng, SĐT, link avatar, tên trường/địa điểm cụ thể.

## 5.3 Gộp tất cả qua script D3

```
python data/v2/build_training_set.py data/v2/vihsd_converted.csv data/v2/zalo_labeled.csv
```
(Thêm đường dẫn các file vào sau lệnh — script ở Phần 4 đã nhận tham số dòng lệnh.)

## 5.4 Cân bằng nhãn — bước không được bỏ

Nhìn bảng thống kê in ra:
- Nhãn nào **< 100 câu**: seed 500 câu (100/nhãn) đã đảm bảo sàn — nếu vẫn thiếu nghĩa
  là seed chưa viết đủ hoặc Zalo gán nhãn chưa xong → viết bổ sung đúng quy tắc D2,
  ghi chú vào NOTES.md "bổ sung đợt 2".
- Nhãn nào **gấp ≥ 5 lần** nhãn khác (thường nhãn 0 từ ViHSD rất đông) → có thể bớt
  ngẫu nhiên nhãn đông xuống (script tự thêm bước lấy mẫu, cùng SEED 2026), vì lệch quá
  model sẽ bỏ rơi nhãn ít.
- Mục tiêu chốt: **mỗi nhãn 100–500 câu, tổng 1.500–2.500 câu**. Đừng tham nhiều quá —
  3.000 câu nhãn 0 và 80 câu nhãn 4 thì F1 nhãn 4 vẫn tệ.

**Thế nào là XONG:** thống kê in ra đạt mục tiêu trên + NOTES.md ghi rõ nguồn từng phần.

---

# PHẦN 6 — THU THẬP TỪ NGỮ HỌC SINH THẬT (việc phụ, làm DỐC theo D2)

Trong lúc viết 500 câu và gán nhãn Zalo, bạn chính là người **sát nhất với ngôn ngữ
thật** — mở thêm 1 file `data/v2/tu_khoa_thuc_te.md`, mỗi khi gặp từ lóng/thành ngữ
đáng chú ý thì ghi vào đúng level:

```
## Level 1 (khó chịu): bực, kệ m, thôi khỏi...
## Level 2 (nói xấu/cô lập): gato, bđh (bốc đồng?) , ghép bả, bóc phốt (3?)...
## Level 3 (đe dọa danh dự): tung ảnh, xóa sổ, bóc phốt, phốt, báo mẹ...
## Level 4 (thể xác): chờ mày, tìm nhau, giải quyết, cho biết mặt, vỡ mồm...
```

Mục tiêu **mỗi level ≥ 25 từ** — bàn giao cho mảng AI cập nhật `ai_engine.py` (việc A5,
hạn 16/10). Đây là thứ làm tính ứng dụng cao: model dự phòng "hiểu tiếng trẻ" cả khi
mạng chậm hoặc model chưa nối.

---

# PHẦN 7 — BÀN GIAO CHO MẢNG AI (19/10 tối, trước 7h ngày 20/10)

1. **Upload lên Google Drive:** vào `drive.google.com` → thư mục `MyDrive/steg-shield/`
   → kéo thả `combined_dataset.csv` vào (notebook Colab đọc từ đường dẫn này).
2. Gửi tin nhắn nhóm (khuôn mẫu):
   > Đã bàn giao bộ dữ liệu cho mảng AI:
   > - File: combined_dataset.csv (đã upload Drive)
   > - Tổng: X câu thật + Y câu seed (tổng Z)
   > - Phân bố: 0=…, 1=…, 2=…, 3=…, 4=…
   > - Đã làm sạch: hết CJK, hết trùng, tách 80/10/10 seed 2026
   > - NOTES.md đính kèm — có gì cần chỉnh báo ngay
3. Đi cùng 1 tin nhắn là file `NOTES.md` — mảng AI sẽ lấy số liệu này viết biên bản
   đánh giá `docs/PHOBERT_EVAL.md` (phần "Bộ dữ liệu: tổng số câu, số câu mỗi nhãn, nguồn").

---

# PHẦN 8 — LỖI HAY GẶP & CÁCH XỬ LÝ

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `UnicodeDecodeError` khi đọc file | File không phải UTF-8 | Mở lại file trong VS Code → góc dưới phải bấm "UTF-8" → "Reopen with Encoding" → UTF-8; hoặc `pd.read_csv(f, encoding="utf-8-sig")` |
| Câu bị lệch cột khi mở bằng Excel | Câu chứa dấu phẩy mà không bọc ngoặc kép | Luôn bọc `"câu"` trong ngoặc kép; câu có ngoặc kép bên trong thì viết thành 2 dấu: `"noi ""tuyet doi"" la..."` |
| `KeyError: 'label'` | Tên cột không đúng | Mở 3 dòng đầu file kiểm tra; chuẩn hóa tên cột thành `text,label` |
| Bảng thống kê nhãn 4 gần như 0 | ViHSD không có nhãn 4 | Bổ sung câu seed nhãn 4 (đúng quy tắc D2) — đã ghi ở 5.4 |
| Nhãn 0 đông gấp nhiều lần nhãn khác | ViHSD clean rất nhiều | Lấy mẫu giảm nhãn 0 (SEED 2026) — 5.4 |
| Chạy lại ra kết quả khác lần trước | Quên đặt `random_state=SEED` trong tách | Kiểm tra cả 2 lần `train_test_split` đều có `random_state=SEED` |
| Colab báo hết RAM khi huấn luyện | Dataset quá lớn (hiếm) | Giữ tổng ≤ ~3.000 câu là an toàn với T4 GPU |

---

# PHẦN 9 — BẢNG THUẬT NGỮ NHANH

| Từ | Nghĩa |
|---|---|
| CSV | File văn bản dạng bảng, mỗi dòng 1 bản ghi, cột cách bằng dấu phẩy |
| UTF-8 | Bảng mã lưu được tiếng Việt — mặc định của VS Code, đừng đổi |
| Regex (biểu thức chính quy) | "mẫu tìm kiếm" mạnh — dùng để bắt ký tự lạ |
| Dedupe | Xóa bản ghi trùng lặp |
| Stratified split | Chia tập giữ nguyên tỷ lệ nhãn |
| Seed / random_state | Hạt ngẫu nhiên cố định để kết quả lặp lại được |
| Label noise | Nhãn sai/không nhất quán — "chất độc" của bộ dữ liệu |
| F1 macro | Điểm trung bình F1 của cả 5 nhãn — nhãn ít câu cũng được tính công bằng |
| Confusion matrix | Bảng cho biết model nhầm nhãn nào thành nhãn nào |

---

# PHẦN 10 — LỊCH RIÊNG CỦA BẠN (đối chiếu lịch 3 mảng)

| Ngày | Việc của bạn |
|---|---|
| 14/10 (hôm nay) | **D1 làm sạch + NOTES.md** (bù hạn trễ) → tối bắt đầu viết seed |
| 15/10 | **Nháp 500 câu xong** (mỗi người ~250); tải + quy đổi ViHSD |
| 16/10 | **✅ Hoàn thiện 500 câu + kiểm tra chéo; D3 script + D4 gộp**; cân bằng nhãn; bàn giao bộ từ khóa thực tế |
| 17/10 | Xem thống kê cùng mảng AI; bổ sung nhãn yếu (nếu F1 vòng 1 thấp) |
| 18/10 | Kiểm tra chéo nhãn lần cuối với mảng AI |
| **19/10** | **Chốt bộ dữ liệu sạch trước 7h sáng 20/10** |
| 20/10 | Trực hỗ trợ ngày ra mắt — theo dõi SMS + Sheet |
| 21–25/10 | Bổ sung data nhãn yếu nếu F1 < 0,85 (vòng 2 huấn luyện hạn 25/10) |

> Nhắc hằng tối 20h — trả lời 3 câu trong họp nhóm: hôm nay xong gì? mai làm gì? kẹt gì cần giúp?
