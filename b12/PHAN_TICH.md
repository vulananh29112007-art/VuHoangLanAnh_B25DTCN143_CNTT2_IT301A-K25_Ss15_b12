# Phân tích và thiết kế: công cụ đo số phép so sánh

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `make_data` | `kind: str`, `n: int`, `seed: int = 15` | `list[int]` gồm `n` số nguyên phân biệt thuộc loại `kind` (`"xáo trộn"`, `"đã xếp"`, `"xếp ngược"`, `"gần xếp xong"`). | - **Lặp lại được:** cùng `(kind, n, seed)` luôn trả về cùng một list.<br>- **Dữ liệu quá nhỏ (`n < 2`):** loại `"gần xếp xong"` không đổi chỗ cặp nào, vẫn trả về list độ dài `n` (`[]` hoặc `[x]`).<br>- **Tên sai:** `kind` khác 4 loại chuẩn thì ném `ValueError("Loại dữ liệu không hợp lệ: <kind>")`. |
| `count` | `algorithm: str`, `data: list` | `int` — tổng số phép so sánh hai phần tử khi chạy `algorithm` (`"selection"`, `"bubble"`, `"insertion"`) trên bản chép của `data`. | - **Không sửa dữ liệu:** `data` gốc giữ nguyên thứ tự sau khi gọi hàm.<br>- **Dữ liệu quá nhỏ (`len(data) < 2`):** trả về `0` (list rỗng hoặc 1 phần tử).<br>- **Tên sai:** `algorithm` khác 3 tên chuẩn thì ném `ValueError("Thuật toán không hợp lệ: <algorithm>")`. |
| `growth` | `algorithm: str`, `kind: str`, `n: int` | `str` theo mẫu `f"{c1} -> {c2} (×{c2 / c1:.2f})"` so sánh số phép so sánh ở kích thước `n` và `2 * n`. | - **Dữ liệu quá nhỏ (`n < 2`):** trả về `"Không đủ dữ liệu"` (tránh chia cho `c1 = 0`).<br>- **Tên sai:** truyền `algorithm` hoặc `kind` sai sẽ ném `ValueError` tương ứng từ `count` / `make_data`. |
| `recommend` | `n: int` | `list[str]` gồm 4 dòng theo thứ tự `xáo trộn`, `gần xếp xong`, `đã xếp`, `xếp ngược`, dạng `<loại>: <selection> / <bubble> / <insertion> -> <kết luận>`. | - **Hòa:** nếu 2 thuật toán cùng ít nhất thì nối bằng `" hoặc "` theo thứ tự `Selection`, `Bubble`, `Insertion` (ví dụ `Bubble hoặc Insertion`); nếu cả 3 bằng nhau (kể cả khi `n < 2` ra `0 / 0 / 0`) thì kết luận `"như nhau"`. |

## 2. Quy trình đo từng bước và hàm tương ứng

Theo quy trình đo thực nghiệm 6 bước (Lesson 04):

1. **B1 — Chọn phép toán đặc trưng để đếm:** Chọn phép so sánh giữa hai phần tử (ví dụ `arr[j] < arr[min_index]`, `arr[j] > arr[j + 1]`, `arr[j] > key`). Bộ đếm `comparisons += 1` được đặt ngay trước mỗi nhánh so sánh trong `count` (qua các hàm phụ `_selection_count`, `_bubble_count`, `_insertion_count`).
2. **B2 — Chuẩn bị bộ dữ liệu đầu vào đại diện:** Hàm `make_data(kind, n, seed=15)` sinh 4 kịch bản dữ liệu (`xáo trộn`, `gần xếp xong`, `đã xếp`, `xếp ngược`) với kích thước `n` kiểm soát được và có thể tái lập.
3. **B3 — Chạy đo trên cùng đầu vào:** Hàm `count(algorithm, data)` chạy từng thuật toán trên bản chép của cùng một list `data` để thu được số phép so sánh công bằng mà không làm biến đổi dữ liệu cho thuật toán kế tiếp.
4. **B4 — Mở rộng kích thước để quan sát tốc độ tăng:** Hàm `growth(algorithm, kind, n)` đo số phép so sánh tại `n` (`c1`) và `2 * n` (`c2`), tính tỉ lệ `c2 / c1` để nhận diện bậc tăng trưởng (`~×2` với tuyến tính `O(n)`, `~×4` với bậc hai `O(n^2)`).
5. **B5 — Tổng hợp và đối chiếu kết quả:** Hàm `recommend(n)` gom kết quả của cả 3 thuật toán trên cả 4 loại dữ liệu thành 4 dòng so sánh trực tiếp.
6. **B6 — Kết luận chọn thuật toán:** Dựa trên dòng kết luận của `recommend(n)` (kèm chỉ số tăng trưởng từ `growth`) để khuyến nghị thuật toán phù hợp nhất cho từng dạng dữ liệu thực tế.

## 3. Hạt giống riêng và bản chép

- **Vì sao `make_data` phải dùng `random.Random(seed)` riêng thay vì gọi `random.sample` trực tiếp:**
  - `random.sample` dùng trạng thái ngẫu nhiên toàn cục của module `random`. Nếu một đoạn mã khác (hoặc một hàm test khác) cũng gọi `random`, trạng thái toàn cục sẽ bị dịch chuyển, khiến `make_data("xáo trộn", 100)` không còn cho ra cùng một list giữa các lần chạy.
  - Tạo đối tượng độc lập `random.Random(seed)` (và `random.Random(seed + 1)` cho 5 lần đổi chỗ của `"gần xếp xong"`) cô lập hoàn toàn bộ sinh số ngẫu nhiên, đảm bảo cùng `(kind, n, seed)` luôn lặp lại đúng một kết quả.
- **Vì sao `count` phải xếp trên bản chép của `data`:**
  - Trong `recommend(n)`, cùng một list `data` được truyền lần lượt cho `selection`, `bubble`, `insertion`. Nếu `count("selection", data)` sắp xếp trực tiếp lên `data`, thì tới lượt `bubble` và `insertion` sẽ nhận phải list **đã xếp sẵn** thay vì dữ liệu ban đầu, làm sai lệch hoàn toàn phép đo (và làm hỏng dữ liệu của người gọi bên ngoài).

## 4. Chạy tay count trên [13, 10, 14]

1. **Selection sort (`selection`) trên `[13, 10, 14]` (`n = 3`):**
   - Lượt `i = 0` (`min_index = 0`):
     - `j = 1`: so sánh `10 < 13` (Đúng -> `min_index = 1`) — phép đếm **1**.
     - `j = 2`: so sánh `14 < 10` (Sai) — phép đếm **2**.
     - Hoán đổi `arr[0]` và `arr[1]` -> `[10, 13, 14]`.
   - Lượt `i = 1` (`min_index = 1`):
     - `j = 2`: so sánh `14 < 13` (Sai) — phép đếm **3**.
     - Hoán đổi `arr[1]` với `arr[1]` -> `[10, 13, 14]`.
   - **Tổng:** `3` phép so sánh.

2. **Bubble sort (`bubble`) trên `[13, 10, 14]` (`n = 3`):**
   - Lượt `i = 0`, `swapped = False`:
     - `j = 0`: so sánh `13 > 10` (Đúng -> đổi chỗ thành `[10, 13, 14]`, `swapped = True`) — phép đếm **1**.
     - `j = 1`: so sánh `13 > 14` (Sai) — phép đếm **2**.
   - Lượt `i = 1`, `swapped = False`:
     - `j = 0`: so sánh `10 > 13` (Sai) — phép đếm **3**.
     - `swapped == False` -> dừng sớm.
   - **Tổng:** `3` phép so sánh.

3. **Insertion sort (`insertion`) trên `[13, 10, 14]` (`n = 3`):**
   - `i = 1`, `key = 10`, `j = 0`:
     - So sánh `13 > 10` (Đúng -> dịch `13` sang phải, `j = -1`, thoát vòng `while` do `j < 0`) — phép đếm **1**.
     - Đặt `10` vào vị trí `0` -> `[10, 13, 14]`.
   - `i = 2`, `key = 14`, `j = 1`:
     - So sánh `13 > 14` (Sai -> dừng vòng `while`) — phép đếm **2**.
     - Giữ `14` tại vị trí `2` -> `[10, 13, 14]`.
   - **Tổng:** `2` phép so sánh.

## 5. Kết luận gửi nhóm

Từ kết quả chạy thực tế với `n = 100`:
- `xáo trộn: 4950 / 4830 / 2388 -> Insertion`
- `gần xếp xong: 4950 / 294 / 104 -> Insertion`
- `đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion`
- `xếp ngược: 4950 / 4950 / 4950 -> như nhau`
- `Insertion, gần xếp xong: 104 -> 204 (×1.96)`
- `Selection, đã xếp: 4950 -> 19900 (×4.02)`

**Khuyến nghị gửi nhóm hạ tầng:**
- **Dữ liệu gần như đã xếp hoặc xáo trộn ngẫu nhiên (cỡ nhỏ):** Nên dùng **Insertion sort**. Trên dữ liệu gần xếp xong, Insertion sort chỉ tốn `104` phép so sánh ở `n = 100`, và khi tăng gấp đôi `n = 200` chỉ tăng lên `204` (`×1.96 ≈ 2`) — dấu hiệu tăng trưởng tuyến tính `O(n)`. Với dữ liệu xáo trộn, Insertion sort vẫn ít phép so sánh nhất (`2388`, khoảng một nửa so với Selection và Bubble).
- **Dữ liệu đã xếp sẵn:** **Bubble sort** (có cờ dừng sớm) và **Insertion sort** cùng đạt tối ưu `99` phép so sánh (`O(n)`).
- **Tránh dùng Selection sort cho dữ liệu đã xếp / gần xếp xong:** Selection sort luôn tốn `n(n - 1)/2` phép so sánh bất kể thứ tự đầu vào (`4950` ở `n = 100` và `19900` ở `n = 200`, tỉ lệ `×4.02 ≈ 4`), thể hiện rõ dấu hiệu `O(n^2)`.
- **Dữ liệu xếp ngược hoàn toàn:** Cả 3 thuật toán đều rơi vào trường hợp xấu nhất `4950` phép so sánh (`O(n^2)`), không có thuật toán nào vượt trội hơn về số phép so sánh.

## 6. Bộ dữ liệu thử

| Bẫy kiểm tra | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| Lặp lại được | `make_data("xáo trộn", 5) == make_data("xáo trộn", 5)` | `True` (`[988, 213, 11, 533, 753]`) | `True` (`[988, 213, 11, 533, 753]`) |
| Không sửa dữ liệu | `d = [3, 1, 2]; count("bubble", d)` | Trả về `3`, `d` vẫn là `[3, 1, 2]` | `3`, `d` vẫn là `[3, 1, 2]` |
| Tên thuật toán sai | `count("heap", [3, 1, 2])` | Ném `ValueError: Thuật toán không hợp lệ: heap` | `ValueError: Thuật toán không hợp lệ: heap` |
| Tên loại dữ liệu sai | `make_data("ngẫu nhiên", 5)` | Ném `ValueError: Loại dữ liệu không hợp lệ: ngẫu nhiên` | `ValueError: Loại dữ liệu không hợp lệ: ngẫu nhiên` |
| Hòa (2 và 3 thuật toán) | `recommend(100)` (dòng `đã xếp` và `xếp ngược`) | `đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion`; `xếp ngược: 4950 / 4950 / 4950 -> như nhau` | `đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion`; `xếp ngược: 4950 / 4950 / 4950 -> như nhau` |
| Dữ liệu quá nhỏ | `count("insertion", [])`, `count("bubble", [7])`, `growth("bubble", "xáo trộn", 1)` | `0`, `0`, `"Không đủ dữ liệu"` | `0`, `0`, `"Không đủ dữ liệu"` |

## 7. Độ phức tạp

- **Độ phức tạp thời gian của `count(algorithm, data)`** (với `n = len(data)`):
  - `selection`: Tốt nhất `O(n^2)`, xấu nhất `O(n^2)` (luôn chạy đủ `n(n - 1)/2` phép so sánh).
  - `bubble` (có cờ `swapped`): Tốt nhất `O(n)` (khi mảng đã xếp sẵn, dừng ngay sau lượt đầu `n - 1` phép so sánh); xấu nhất `O(n^2)` (khi mảng xếp ngược).
  - `insertion`: Tốt nhất `O(n)` (khi mảng đã xếp sẵn, mỗi phần tử chỉ so 1 lần); xấu nhất `O(n^2)` (khi mảng xếp ngược).
- **Độ phức tạp thời gian của `recommend(n)`:**
  - Với mỗi trong 4 loại dữ liệu, `make_data` tốn `O(n^2)` (do `_sort_ascending` dùng Insertion sort trên 3 loại có sắp xếp, còn `xáo trộn` tốn `O(n)`), và `count` chạy cả 3 thuật toán trên mảng kích thước `n` tốn tối đa `O(n^2)` (khi chạy Selection sort hoặc trường hợp xấu nhất của Bubble/Insertion).
  - Do đó tổng độ phức tạp thời gian của `recommend(n)` là `O(n^2)`.
