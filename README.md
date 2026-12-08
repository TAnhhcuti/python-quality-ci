# Xây dựng hệ thống tự động kiểm tra chất lượng mã nguồn bằng GitHub Actions

Kho mẫu dùng Python 3.12, Ruff và pytest để kiểm tra cú pháp, quy tắc lint,
định dạng và nghiệp vụ của hàm tính tổng đơn hàng. Ngưỡng miễn phí giao
hàng là 300.000 đồng, phí giao hàng dưới ngưỡng là 20.000 đồng.

## 1. Chạy trên máy

Mở terminal ở thư mục chứa README. Trên macOS/Linux chạy:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/quality.py
```

Trên Windows PowerShell, dùng trực tiếp Python trong môi trường ảo:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/quality.py
```

Bản sạch trả về mã 0 và sáu test đạt. Xem `reports/summary.md`,
`reports/results.csv`, bốn tệp `.log` và `reports/pytest.xml`.
Nếu một bước lỗi, lệnh vẫn chạy các bước còn lại và trả về mã 1.

## 2. Đưa lên GitHub

1. Giải nén ZIP. Mở terminal ngay thư mục có `README.md`, `app/`, `tests/`
   và `.github/`. Bật hiển thị tệp ẩn nếu cần tìm `.github`.
2. Đăng nhập GitHub. Tạo repository mới, ví dụ `python-quality-ci`.
   Chọn Private nếu muốn giới hạn người xem. Để repository trống, bỏ chọn
   tạo README, .gitignore và license trên GitHub.
3. Nếu Git yêu cầu thiết lập tác giả, chạy `git config user.name "Họ Tên"`
   và `git config user.email "EMAIL_GIT_CUA_BAN"` sau lệnh `git init`.
   Dùng email đã xác minh hoặc địa chỉ noreply trong cài đặt GitHub.
4. Thay `TEN_TAI_KHOAN` bằng tên đăng nhập của bạn rồi chạy:

```bash
git init
git branch -M main
git add .
git status --short
git commit -m "Add Python quality checks and tests"
git remote add origin https://github.com/TEN_TAI_KHOAN/python-quality-ci.git
git push -u origin main
```

Git HTTPS có thể yêu cầu xác thực qua Git Credential Manager hoặc trình duyệt.
Nếu đã dùng GitHub CLI, có thể chạy `gh auth login` và `gh auth setup-git`
trước khi push. Tránh dùng mật khẩu GitHub làm mật khẩu Git qua HTTPS.

5. Mở tab **Actions** → **Kiem tra chat luong Python** → lượt chạy mới nhất.
   Trong **Summary**, xem bảng 4 bước. Mở job **Python quality checks** để xem
   log. Ở cuối Summary, tải artifact **quality-report**.
6. Nếu tab Actions chưa có lượt chạy, kiểm tra tệp
   `.github/workflows/quality.yml` đã được commit và xuất hiện trên nhánh đang
   push. Kiểm tra quyền dùng Actions trong **Settings → Actions → General**
   hoặc chính sách của tổ chức nếu repository thuộc tổ chức.

Workflow chạy khi push lên nhánh, khi mở/cập nhật/mở lại pull request hướng
vào `main` theo các sự kiện mặc định và khi chạy thủ công từ tab Actions
sau khi workflow có trên nhánh mặc định. Một lượt push kiểm tra ảnh chụp
của commit đầu nhánh được push. Để lấy một lượt chạy cho từng commit demo,
hãy push từng commit riêng. Một nhánh có PR đang mở có thể phát sinh hai
lượt chạy khi push, theo sự kiện push và pull_request.

## 3. Tạo minh chứng thành công → thất bại → khôi phục

Sau lượt thành công trên `main`:

1. Chạy `git switch -c demo/loi-nghiep-vu`. Trong `app/order.py`, đổi
   `subtotal >= FREE_SHIPPING_THRESHOLD` thành
   `subtotal > FREE_SHIPPING_THRESHOLD`.
2. Chạy các lệnh dưới đây. Mở Actions, chờ lượt push của nhánh demo hoàn tất.
   Xác nhận **syntax**, **lint**, **format** đạt và **tests** lỗi. Ca sát
   ngưỡng sẽ ghi nhận 320.000 đồng thay vì 300.000 đồng.

```bash
git add app/order.py
git commit -m "Demo regression at free shipping threshold"
git push -u origin demo/loi-nghiep-vu
```

3. Tùy phần trình diễn, tạo PR từ nhánh demo vào `main` và xem mục
   **Checks**. Để sửa, đổi lại `>` thành `>=`, rồi chạy:

```bash
git add app/order.py
git commit -m "Restore free shipping at threshold"
git push
```

4. Mở lượt chạy mới và xác nhận cả bốn bước đạt. Ghi URL lượt chạy,
   commit SHA, trạng thái, ảnh Summary và artifact vào phụ lục báo cáo.
   Giữ lại URL lượt đỏ để giảng viên đối chiếu. Nếu trình diễn PR, có thể
   đóng PR sau khi lấy minh chứng.

## 4. Lặp lại đủ sáu kịch bản

Từ bản mã sạch, chạy `python scripts/demo.py` hoặc dùng Python trong
`.venv` như ở mục 1. Script tạo bản sao tạm cho mỗi ca, thực thi cùng
trình kiểm tra và đối chiếu với trạng thái mong đợi. Kết quả nằm trong
`reports/demo/`; bản đã đo trong môi trường soạn báo cáo nằm ở `evidence/`.
Đường dẫn tạm và thời gian trong log có thể khác ở mỗi lần chạy.

| Ca | Thay đổi trên bản sạch | Bước trả mã khác 0 |
| --- | --- | --- |
| TC01 | Giữ nguyên mã | Không có |
| TC02 | Tạo `app/syntax_demo.py` chứa `def broken(:` | syntax, lint, format |
| TC03 | Tạo `app/lint_demo.py` chứa `import math` | lint |
| TC04 | Đổi `unit_price * quantity` thành `unit_price*quantity` | format |
| TC05 | Đổi `>=` thành `>` ở ngưỡng miễn phí giao | tests |
| TC06 | Kết hợp các thay đổi ở TC03, TC04 và TC05 | lint, format, tests |

Các tổng trong `scenarios.csv` đếm **lượt bước lỗi**, không cộng mã thoát
và không đếm số lỗi gốc. Một tệp sai cú pháp có thể khiến ba bước báo lỗi.
Muốn tái hiện từng ca trên GitHub, bắt đầu mỗi nhánh demo từ `main` sạch,
áp dụng đúng thay đổi rồi commit và push riêng.

## 5. Tra cứu và xử lý lỗi

| Bước | Cách xử lý |
| --- | --- |
| syntax | Mở `syntax.log`, sửa tệp và dòng ở `SyntaxError`. |
| lint | Xem mã quy tắc trong `lint.log`. Ví dụ, F401 là import chưa dùng. |
| format | Chạy `python -m ruff format app tests scripts`, xem diff rồi commit. |
| tests | Xem ca thất bại và giá trị thực tế/kỳ vọng trong `tests.log`. |
| Thiết lập môi trường | Nếu không có bảng kiểm tra, mở các bước checkout, cài Python và cài phụ thuộc để xác định lỗi hạ tầng. |

Trong lần chạy bình thường, artifact được giữ tối đa 14 ngày theo cấu hình
workflow. Với lượt bị hủy hoặc thất bại trước khi có tệp báo cáo, xem log
trực tiếp trong Actions.
