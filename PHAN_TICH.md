# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add(code, rating)` | `code: str`, `rating: int \| float` | `"Đã thêm <MÃ>: <rating> sao"` và chèn shop vào đúng hạng trong bảng. | Thứ tự kiểm tra: mã -> điểm -> trùng. Bẫy 1 (`" sl103 "` chuẩn hóa thành `SL103`; `SL10`, `SL1A4`, `SL1001` -> `"Mã không hợp lệ: <MÃ>"`). Bẫy 2 (cùng điểm): mã nhỏ đứng trước. Bẫy 3 (`< 0`, `> 5`, không phải số/là `bool`): `"Điểm không hợp lệ: <rating>"`. Trùng mã (kể cả khác kiểu): `"Shop đã có: <MÃ>"`. |
| `update(code, rating)` | `code: str`, `rating: int \| float` | `"Đã cập nhật <MÃ>: <cũ> -> <mới> sao"`, đưa shop về đúng hạng mới (không trùng, không đổi số shop). | Kiểm tra điểm **trước**: Bẫy 3 -> `"Điểm không hợp lệ: <rating>"` (bảng không đổi). Không tìm thấy shop -> `"Không có shop <MÃ>"`. Bẫy 4: tăng từ cuối lên đầu hoặc giảm từ đầu xuống cuối vẫn đúng hạng duy nhất. |
| `top(k)` | `k: int` | `list[str]` tối đa `k` dòng dạng `"<i>. <MÃ> <rating> sao"`. | `k <= 0` hoặc bảng rỗng: `[]`. `k > n`: trả về toàn bộ bảng `n` dòng. |
| `rank_of(code)` | `code: str` | `"<MÃ> đứng thứ <hạng>/<n>"` (hạng đếm từ 1). | Bẫy 1: chuẩn hóa mã trước khi tra. Không có shop: `"Không có shop <MÃ>"`. |

## 2. Thiết kế dữ liệu và hàm so sánh

- **Cấu trúc lưu trữ:**
  - `self._board` (`list` các tuple `(code, rating)`): **luôn được giữ ở trạng thái đã xếp hạng** (từ hạng 1 đến hạng `n`), giúp `top(k)` lấy trực tiếp phần đầu và `add`/`update` chỉ cần chèn một lượt thay vì xếp lại cả bảng.
  - `self._ratings` (`dict` ánh xạ `code -> rating`): giúp kiểm tra "shop đã có" (trong `add`, `update`, `rank_of`) và lấy điểm cũ (trong `update`) chỉ tốn **O(1) trung bình** bằng bảng băm.
- **Hàm so sánh "cặp `a` đứng trước cặp `b`" (`_comes_before(a, b)`):**
  - *Bằng lời:* Shop `a` đứng trước shop `b` khi điểm của `a` **lớn hơn** điểm của `b`; hoặc nếu hai shop **cùng điểm**, shop có **mã chuỗi nhỏ hơn** (theo thứ tự từ điển) đứng trước.
  - *Mã giả:*

```text
HÀM comes_before(a, b):   // a = (code_a, rating_a), b = (code_b, rating_b)
    NẾU rating_a > rating_b:
        TRẢ VỀ True
    NẾU rating_a == rating_b VÀ code_a < code_b:
        TRẢ VỀ True
    TRẢ VỀ False
```

## 3. Giải thuật update từng bước và lưu đồ

**Các bước của `update(code, rating)`:**
- **B1:** Kiểm tra `rating` hợp lệ (`int`/`float`, không phải `bool`, nằm trong `[0, 5]`). Nếu sai, trả về `"Điểm không hợp lệ: <rating>"`.
- **B2:** Chuẩn hóa `clean_code = normalize(code)`.
- **B3:** Kiểm tra `clean_code in self._ratings`. Nếu chưa có, trả về `"Không có shop <clean_code>"`.
- **B4:** Lưu `old_rating = self._ratings[clean_code]`. Duyệt `self._board` tìm vị trí `pos` của `clean_code` và gỡ phần tử đó bằng `self._board.pop(pos)`.
- **B5:** Cập nhật `self._ratings[clean_code] = rating`, rồi gọi `_insert_entry((clean_code, rating))` (thêm tạm vào cuối và dịch các phần tử đứng sau nó sang phải theo `_comes_before`, không dùng `sort()`, `sorted()`, `insert()`).
- **B6:** Trả về `"Đã cập nhật <clean_code>: <old_rating> -> <rating> sao"`.

**Lưu đồ:**

```text
Bắt đầu update(code, rating)
   |
   v
[rating hợp lệ in [0, 5]?] --Không--> Trả "Điểm không hợp lệ: <rating>"
   | Có
   v
clean_code <- normalize(code)
   |
   v
[clean_code có trong _ratings?] --Không--> Trả "Không có shop <clean_code>"
   | Có
   v
Lưu old_rating; tìm & pop(pos) shop khỏi _board
   |
   v
Cập nhật _ratings[clean_code] = rating
   |
   v
Chèn (clean_code, rating) vào _board (1 lượt Insertion sort)
   |
   v
Trả "Đã cập nhật <clean_code>: <old_rating> -> <rating> sao"
```

**Vì sao phải bỏ shop khỏi bảng trước khi chèn lại?**
- Nếu không gỡ bản cũ trước khi gọi `_insert_entry`, shop đó sẽ **xuất hiện hai lần** trong bảng (một ở điểm cũ, một ở điểm mới) và làm sai số lượng shop `len(_board)`.
- Khi đã gỡ đúng 1 phần tử ra khỏi danh sách đã xếp, `n - 1` phần tử còn lại **vẫn giữ nguyên thứ tự đã xếp**, nên dù điểm mới **tăng** hay **giảm**, ta đều chỉ cần dùng lại đúng một lượt chèn Insertion sort để đưa shop về hạng mới chính xác.

## 4. Chạy tay bảy lệnh add

| Lệnh | Thông báo | Bảng `_board` sau lệnh (đã xếp) |
|---|---|---|
| 1. `add("SL101", 4.6)` | `Đã thêm SL101: 4.6 sao` | `[("SL101", 4.6)]` |
| 2. `add("SL102", 4.9)` | `Đã thêm SL102: 4.9 sao` | `[("SL102", 4.9), ("SL101", 4.6)]` |
| 3. `add(" sl103 ", 4.6)` | `Đã thêm SL103: 4.6 sao` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` |
| 4. `add("SL1A4", 4.0)` | `Mã không hợp lệ: SL1A4` | Không đổi |
| 5. `add("SL104", 5.3)` | `Điểm không hợp lệ: 5.3` | Không đổi |
| 6. `add("SL101", 3.0)` | `Shop đã có: SL101` | Không đổi |
| 7. `add("SL105", 3.8)` | `Đã thêm SL105: 3.8 sao` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6), ("SL105", 3.8)]` |

## 5. Bộ dữ liệu thử

| STT | Đầu vào (phủ đủ 5 bẫy) | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| 1 | Thêm `(' sl109 ', 4.6)`, `('SL101', 4.6)`, `('sl105', 4.6)` (Bẫy 1, 2) | `['1. SL101 4.6 sao', '2. SL105 4.6 sao', '3. SL109 4.6 sao']` | Đúng y hệt |
| 2 | Thêm `('SL10', 4.0)`, `('SL1A4', 4.0)`, `('SL1001', 4.0)` (Bẫy 1) | Đều báo `Mã không hợp lệ: <MÃ>` | Đúng y hệt |
| 3 | `add('SL102', -0.1)`, `add('SL102', 5.1)`, `update('SL101', 7)` (Bẫy 3) | Đều báo `Điểm không hợp lệ: ...`, bảng giữ nguyên 3 shop | Đúng y hệt |
| 4 | `update('SL109', 5.0)` (từ cuối lên đầu — Bẫy 4) | `SL109 đứng thứ 1/3`, bảng đủ 3 shop không trùng | `SL109 đứng thứ 1/3` |
| 5 | `update('SL109', 1.0)` (từ đầu xuống cuối — Bẫy 4) | `SL109 đứng thứ 3/3`, bảng đủ 3 shop không trùng | `SL109 đứng thứ 3/3` |
| 6 | `top(0)` và `rank_of('SL777')` | `[]` và `'Không có shop SL777'` | `[]` và `'Không có shop SL777'` |
| 7 | `1.000` shop và `2.000` lượt cập nhật (Bẫy 5) | Xong trong `3` giây, khớp `sorted` tham chiếu | Đạt (`6 passed` tổng **`0.54s`**) |

## 6. Độ phức tạp

Với `n` là số shop hiện có trong bảng:

| Phương thức | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `add(code, rating)` | **O(n)** (nhanh nhất **O(1)** khi thấp điểm nhất) | **O(1)** mỗi lần thêm (tổng lưu **O(n)**) | Kiểm tra trùng trên `_ratings` là O(1) trung bình; `_insert_entry` dịch tối đa `n` phần tử. |
| `update(code, rating)` | **O(n)** | **O(1)** | Tìm shop trên `_board` (O(n)), gỡ bằng `pop(pos)` (O(n)) và chèn lại 1 lượt Insertion sort (O(n)). |
| `top(k)` | **O(min(k, n))** | **O(min(k, n))** | Chỉ cắt và định dạng tối đa `k` phần tử đầu của `_board` đã xếp sẵn. |
| `rank_of(code)` | **O(n)** (không có: **O(1)**) | **O(1)** | Kiểm tra tồn tại trên `_ratings` là O(1); nếu có thì duyệt tuyến tính `_board` tìm hạng. |

**So sánh với việc xếp lại cả bảng bằng Insertion sort sau mỗi lần cập nhật:**
- Chạy lại Insertion sort toàn bảng sau mỗi `update` (khi bảng đã thay đổi điểm một shop) vẫn phải kiểm tra qua lại cả `n` phần tử (và xấu nhất tốn tới **O(n²)** nếu phần tử đảo mạnh); ngược lại, cách gỡ đúng shop đó và chèn lại một lượt chỉ tốn **O(n)** mỗi lần `update` — với 1.000 shop và 2.000 lần cập nhật, toàn bộ test hoàn tất chỉ trong `0.54s`.
