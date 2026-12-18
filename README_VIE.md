# Kiều hối, tỷ giá thực đa phương và khối lượng nhập khẩu hàng hóa

[English](README.md) | [Tiếng Việt](README_VIE.md)

Nghiên cứu dữ liệu bảng đa quốc gia (năm 2026) kiểm định xem dòng kiều hối (phần trăm GDP) có đi kèm mức tăng khối lượng nhập khẩu hàng hóa thông qua lên giá tỷ giá thực đa phương trên hơn 130 nền kinh tế giai đoạn 2005 đến 2024 hay không.

Xem bản tóm tắt case study đầy đủ trên [Notion](https://app.notion.com/p/416c7c48c666815e890ac960203165f1).

## Kết quả chính

- Tỷ giá thực đa phương và nhập khẩu: Tỷ giá thực đa phương tăng 1% đi kèm khối lượng nhập khẩu tăng 0,238% (`p = 0,0013`, khoảng tin cậy 95% từ `0,093%` đến `0,383%`; 2.468 quan sát, 136 nền kinh tế), giữ vững khi loại từng quốc gia, cắt cực trị, loại khủng hoảng và đổi sang rổ 65 đối tác.
- Kênh trực tiếp ngoài tỷ giá: Khi cố định tỷ giá thực đa phương, GDP thực, hiệu quả tài chính và tín dụng tư nhân, tăng 1 điểm phần trăm kiều hối trên GDP đi kèm tăng 1,05% nhập khẩu (`p = 0,0300`; `+1,02%`, `p = 0,0518` trên mẫu giao chung).
- Kênh gián tiếp qua tỷ giá thực đa phương: Chưa đủ bằng chứng trên 2.311 quan sát giao chung (130 nền kinh tế), với ước lượng `-0,105%` trên mỗi điểm phần trăm kiều hối trên GDP (khoảng bootstrap 95% từ 999 lượt chạy từ `-0,307%` đến `+0,040%`).
- Lý do chặng đầu gần như phẳng: Khi tách tỷ giá thực đa phương thành tỷ giá danh nghĩa đa phương và giá tương đối hàm ý, hai thành phần triệt tiêu nhau: giá tương đối tăng (`+1,29%`, `p = 0,007`) còn tỷ giá danh nghĩa đa phương giảm (`-1,73%`, `p = 0,012`).

![Hệ số ước lượng mô hình hiệu ứng cố định hai chiều và khoảng tin cậy](figures/01_fe_uncertainty.png)

![Ước lượng kênh truyền dẫn gián tiếp trên mẫu giao chung bằng bootstrap theo quốc gia](figures/02_transmission.png)

## Dữ liệu và cấu trúc kho lưu trữ

Gói mã gọn gồm bảng dữ liệu đã làm sạch, ghi chú nguồn, biểu đồ và mã ước lượng chính (dữ liệu thô bên thứ ba và toàn văn bài nghiên cứu đã chặn bằng `.gitignore`):

- `data/final.csv`: Bảng quốc gia-năm đã chuẩn hóa (5.500 dòng, 220 nền kinh tế, 2000-2024) kèm cờ chọn mẫu.
- `data/bootstrap_plan.csv`: Lịch tái lấy mẫu cố định cho 999 lượt bootstrap ghép cặp theo quốc gia.
- `docs/DATA_SOURCES.md`: Danh mục nguồn dữ liệu và quy tắc xử lý đo lường.
- `stata/run_analysis.do`: Tệp lệnh Stata 17 chạy kiểm định, hiệu ứng cố định hai chiều, phân tách tỷ giá, bootstrap và độ vững.
- `python/`: Các tệp cốt lõi (`clean.py`, `estimators.py`, `bootstrap.py`, `plot_results.py`) để kiểm tra dữ liệu, đối chiếu và vẽ biểu đồ.
- `figures/`: Ba biểu đồ PNG dùng trên trang case study Notion.

## Cách chạy lại và phạm vi diễn giải

Trong Stata 17, chạy `stata/run_analysis.do` từ thư mục gốc (tự kiểm tra gói SSC và đọc `data/final.csv` kèm `data/bootstrap_plan.csv`). Với nhánh Python, cài thư viện từ `python/requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r python/requirements.txt
```

Các kiểm định mô hình bảng động hai bước không đạt chuẩn hợp lệ (tự tương quan bậc hai `p < 0,001` ở phương trình tỷ giá; Hansen `p = 0,0152` ở phương trình nhập khẩu). Toàn bộ ước lượng là mối liên hệ có điều kiện trong nội bộ từng nền kinh tế, chứ không chứng minh quan hệ nhân quả.
