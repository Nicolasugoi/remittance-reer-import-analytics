# Kiều hối, tỷ giá hiệu lực thực và khối lượng nhập khẩu hàng hóa

[English](README.md) | [Tiếng Việt](README_VIE.md)

Kho lưu trữ này tổng hợp phần dữ liệu bảng, mã nguồn ước lượng và biểu đồ chính từ khóa luận tốt nghiệp ngành Kinh tế Quốc tế của mình tại Trường Đại học Ngoại thương (năm 2026). Đề tài kiểm định xem dòng kiều hối (tính theo phần trăm GDP) có đi kèm mức tăng của khối lượng nhập khẩu hàng hóa thông qua cơ chế lên giá của tỷ giá hiệu lực thực (REER) trên mẫu hơn 130 nền kinh tế giai đoạn 2005 đến 2024 hay không.

Xem bản tóm tắt case study đầy đủ trên [Notion](https://app.notion.com/p/416c7c48c666815e890ac960203165f1).

## Kết quả chính

- Tỷ giá hiệu lực thực và khối lượng nhập khẩu hàng hóa (chặng hai): Khi tỷ giá hiệu lực thực tăng thêm 1%, khối lượng nhập khẩu hàng hóa tăng bình quân 0,238% (`p = 0,0013`, khoảng tin cậy 95% phân cụm theo quốc gia từ `0,093%` đến `0,383%`, trên 2.468 quan sát quốc gia-năm của 136 nền kinh tế). Kết quả này giữ ổn định qua các phép kiểm tra độ vững bao gồm loại trừ từng quốc gia, xử lý giá trị cực trị ở ngưỡng 1% và 99%, loại giai đoạn khủng hoảng và thay bằng rổ tỷ giá hẹp 65 đối tác.
- Kênh tác động trực tiếp của kiều hối ngoài tỷ giá: Khi giữ cố định tỷ giá hiệu lực thực, GDP thực, hiệu quả tổ chức tài chính và tín dụng tư nhân, mỗi điểm phần trăm tăng thêm của kiều hối trên GDP đi kèm mức tăng 1,05% khối lượng nhập khẩu hàng hóa (`p = 0,0300` trên mẫu phương trình nhập khẩu; `+1,02%` với `p = 0,0518` trên mẫu giao chung).
- Kênh gián tiếp qua tỷ giá hiệu lực thực: Dữ liệu chưa đủ cơ sở xác nhận kênh truyền dẫn này. Trên mẫu giao chung gồm 2.311 quan sát quốc gia-năm của 130 nền kinh tế, tác động gián tiếp ước lượng ở mức `-0,105%` trên mỗi điểm phần trăm kiều hối trên GDP, với khoảng tin cậy 95% từ 999 lượt tái lấy mẫu ghép cặp theo quốc gia chạy từ `-0,307%` đến `+0,040%` (chứa giá trị 0).
- Lý do chặng đầu gần như phẳng ở mức tổng hợp: Khi tách tỷ giá hiệu lực thực thành tỷ giá hiệu lực danh nghĩa (NEER) và giá tương đối hàm ý (`ln REER = ln NEER + RP`) trên mẫu giao chung, hai thành phần đi ngược chiều và bù trừ nhau. Dòng kiều hối đi kèm mức tăng của giá tương đối hàm ý (`+1,29%`, `p = 0,007`) nhưng lại đi kèm mức giảm của tỷ giá hiệu lực danh nghĩa (`-1,73%`, `p = 0,012`).

![Hệ số ước lượng mô hình hiệu ứng cố định hai chiều và khoảng tin cậy](figures/01_fe_uncertainty.png)

![Ước lượng kênh truyền dẫn gián tiếp trên mẫu giao chung bằng bootstrap theo quốc gia](figures/02_transmission.png)

## Dữ liệu và cấu trúc kho lưu trữ

Kho lưu trữ này chỉ giữ lại bộ dữ liệu bảng đã làm sạch, ghi chú nguồn dữ liệu, biểu đồ và các tệp mã cốt lõi để dễ kiểm tra cấu trúc tính toán, chứ không đăng kèm các tệp dữ liệu thô từ bên thứ ba hay toàn văn khóa luận (các nhóm tệp này đã được chặn bằng `.gitignore`):

- `data/final.csv`: Bộ dữ liệu bảng theo quốc gia và năm đã chuẩn hóa (khung 5.500 dòng cho 220 nền kinh tế và vùng lãnh thổ giai đoạn 2000 đến 2024), kèm các cột đánh dấu mẫu ước lượng (`sample_q`, `sample_m`, `sample_common`).
- `data/bootstrap_plan.csv`: Lịch lấy mẫu cố định cho 999 lượt tái lấy mẫu ghép cặp theo quốc gia để đảm bảo kết quả khớp khi chạy lại.
- `docs/DATA_SOURCES.md`: Danh mục nguồn dữ liệu gốc và các quyết định xử lý đo lường (giữ nguyên ô khuyết của kiều hối, xử lý điểm bất thường của Venezuela, giữ khoảng trống lịch năm khi tạo biến trễ).
- `stata/run_thesis.do`: Tệp lệnh Stata 17 chạy lại phần kiểm định lựa chọn mô hình, ước lượng hiệu ứng cố định hai chiều (quốc gia và năm), phân tách tỷ giá hiệu lực thực, tái lấy mẫu bootstrap, các phép kiểm tra độ vững và chẩn đoán mô hình bảng động GMM.
- `python/`: Các tệp Python cốt lõi (`clean.py`, `estimators.py`, `bootstrap.py`, `plot_results.py`) dùng để kiểm tra đầu vào, đối chiếu kết quả và vẽ biểu đồ.
- `figures/`: Ba biểu đồ đã xuất sẵn dùng cho trang case study trên Notion.

## Cách chạy lại mô hình

Với Stata 17, chạy tệp `stata/run_thesis.do` từ thư mục gốc của kho lưu trữ (tệp lệnh tự kiểm tra các gói SSC gồm `xttest3`, `xtserial`, `xtcd2`, `xtscc`, `xtabond2` và đọc trực tiếp `data/final.csv` kèm `data/bootstrap_plan.csv`).

Với nhánh Python, cài đặt thư viện từ `python/requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r python/requirements.txt
```

## Phạm vi và giới hạn diễn giải

Các kiểm định chẩn đoán cho mô hình bảng động System-GMM hai bước không đạt điều kiện hợp lệ chuẩn (mô hình tỷ giá hiệu lực thực chính bác bỏ kiểm định tự tương quan bậc hai AR(2) với `p < 0,001`; mô hình nhập khẩu chính bác bỏ kiểm định biến công cụ Hansen với `p = 0,0152`). Các cấu hình này vẫn được giữ nguyên trong mã nguồn để người xem tự kiểm chứng, chứ không loại bỏ hay giấu kết quả bất lợi.

Dù vậy, chưa thể kết luận quan hệ nhân quả từ các ước lượng hiệu ứng cố định hai chiều trên dữ liệu quan sát theo năm. Toàn bộ kết quả chính nên được hiểu là mối liên hệ có điều kiện trong nội bộ từng nền kinh tế, làm cơ sở tham khảo cho phân tích thương mại và tỷ giá chứ không dùng như một mô hình dự báo nhập khẩu riêng lẻ từ kiều hối.
