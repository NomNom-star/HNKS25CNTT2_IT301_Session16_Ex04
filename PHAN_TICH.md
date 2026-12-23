# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

Danh sách chờ `passengers` lưu mỗi hành khách dưới dạng `[ma_ve, nhom, ghe]` theo **thứ tự check-in**. Mọi hàm nghiệp vụ trong `len_may_bay.py` không gọi `input()` hay `print()`, chỉ trả về giá trị hoặc ném `ValueError` khi dữ liệu không hợp lệ; `main.py` đảm nhận nhập/xuất và bắt lỗi để chương trình không dừng đột ngột.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem thứ tự lên máy bay** | Chọn `"1"` (`str`) | Danh sách đã xếp theo thứ tự lên máy bay (trên bản sao, giữ nguyên `passengers`):<br>`1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B`<br>...<br>`6. VJ1001 \| Thường \| ghế 12C` | - **Danh sách trống** (sau khi mời hết): `Không còn khách chờ`<br>- **Bẫy 1 (3 khóa xếp)**: cùng nhóm ưu tiên thì hàng lớn hơn đứng trước (`31A` trước `12C`); cùng hàng thì chữ nhỏ hơn đứng trước (`31A` trước `31F`).<br>- **Bẫy 5 (bất biến danh sách gốc)**: chỉ sắp xếp trên bản sao bằng Insertion sort, danh sách check-in gốc không bị thay đổi. |
| **2. Check-in hành khách** | - `ticket` (`str`): mã vé dạng `VJ` + 4 chữ số<br>- `group` (`str`): tên nhóm<br>- `seat` (`str`): ghế `<1-40><A-F>` | Lưu chuẩn hóa vào cuối `passengers` (ví dụ `["VJ1007", "Thường", "25D"]`) và in:<br>`Đã check-in VJ1007`<br>- **Bẫy 2 (viết khác kiểu)**: `"vj1007"`, `"thường"`, `"25d"` (kể cả khoảng trắng đầu/cuối) đều hợp lệ và lưu dạng chuẩn `"VJ1007"`, `"Thường"`, `"25D"`. | - **Sai định dạng mã vé** (vd `"VN1008"`, `"VJ12"`, `"VJ123A"`): `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`<br>- **Bẫy 3 — Trùng mã vé** (vd `"vj1002"`): `Lỗi: Hành khách đã check-in: VJ1002`<br>- **Sai nhóm** (vd `"VIP"`): `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`<br>- **Sai định dạng ghế** (vd `"0A"`, `"41A"`, `"12G"`, `"A12"`, `"12"`, `""`): `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`<br>- **Bẫy 3 — Trùng ghế** (vd `"31f"` khi đã có `"31F"`): `Lỗi: Ghế 31F đã có người` |
| **3. Mời khách lên máy bay** | `k_text` (`str`): số nguyên từ `1` đến `n` (với `n = len(passengers)`) | Lấy `k` khách đầu theo thứ tự lên máy bay, xóa khỏi `passengers`, giữ nguyên thứ tự check-in của các khách còn lại và in:<br>`Mời lên máy bay: <mã_1>, <mã_2>, ...` | - **Danh sách đang trống (`n = 0`)**: `Không còn khách chờ`<br>- **Bẫy 4 (`k = 0`, `k > n`, `k < 0`, hoặc nhập chữ `"x"`, rỗng `""`)**: `Lỗi: Số khách phải từ 1 đến <n>`<br>- **Bẫy 4 (mời hết `k = n`)**: mời toàn bộ khách và `passengers` trở thành danh sách rỗng `[]`. |
| **4. Thoát** | Chọn `"4"` (`str`) | In `Còn <n> khách chờ. Tạm biệt!` và kết thúc vòng lặp chương trình. | - |
| **Menu sai** | Chuỗi khác `"1"`..`"4"` (vd `"6"`, `"abc"`, `""`) | - | In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và quay lại menu chính. |

## 2. Luồng chương trình

Chương trình CLI khởi tạo dữ liệu mẫu từ `make_passengers()`, sau đó lặp liên tục: hiển thị menu, đọc lựa chọn, gọi hàm nghiệp vụ tương ứng trong khối `try ... except ValueError` (tránh văng lỗi), chỉ thoát khi người dùng chọn `4`.

### Mã giả luồng chính (`main.py`)

```text
Khởi tạo passengers ← make_passengers()

Lặp vô hạn:
    Gọi show_menu()
    choice ← strip(nhập "Chọn chức năng (1-4): ")

    Nếu choice == "1":
        ordered ← boarding_order(passengers)
        Nếu ordered rỗng:
            In "Không còn khách chờ"
        Ngược lại:
            Với mỗi (index, [ticket, group, seat]) trong ordered (bắt đầu từ 1):
                In "{index}. {ticket} | {group} | ghế {seat}"

    Nếu choice == "2":
        ticket ← nhập "Mã vé: "
        group  ← nhập "Nhóm (Hỗ trợ đặc biệt / SkyBoss / Thường): "
        seat   ← nhập "Ghế: "
        Thử:
            normalized_ticket ← check_in(passengers, ticket, group, seat)
            In "Đã check-in {normalized_ticket}"
        Bắt ValueError as err:
            In "Lỗi: {err}"

    Nếu choice == "3":
        Nếu passengers rỗng:
            In "Không còn khách chờ"
        Ngược lại:
            k_text ← nhập "Số khách muốn mời (1-{len(passengers)}): "
            Thử:
                boarded ← board(passengers, k_text)
                In "Mời lên máy bay: " + nối(boarded, ", ")
            Bắt ValueError as err:
                In "Lỗi: {err}"

    Nếu choice == "4":
        In "Còn {len(passengers)} khách chờ. Tạm biệt!"
        Thoát vòng lặp

    Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Khóa so sánh ba tiêu chí

Khi xếp thứ tự lên máy bay, hai hành khách $A$ và $B$ được so sánh tuần tự theo 3 tiêu chí:

1. **Nhóm ưu tiên (tăng dần theo hạng)**:
   - `"Hỗ trợ đặc biệt"` $\rightarrow 0$
   - `"SkyBoss"` $\rightarrow 1$
   - `"Thường"` $\rightarrow 2$
2. **Số hàng ghế (giảm dần — từ cuối máy bay lên đầu)**: hàng $40$ lên trước hàng $1$ (ví dụ hàng `31` đứng trước hàng `12`, hàng `2` đứng trước hàng `1`).
3. **Chữ ghế (tăng dần)**: từ `'A'` đến `'F'` (ví dụ `'A'` đứng trước `'F'`).

### Cách làm hàng giảm dần trong khi hai tiêu chí kia tăng dần

Thay vì viết nhiều nhánh `if / elif` lồng nhau dễ sai sót, ta ánh xạ mỗi hành khách `[ticket, group, seat]` thành một **tuple khóa 3 phần tử**:

$$\text{boarding\_key}(\text{passenger}) = (\text{group\_rank}(\text{group}),\ -\text{row},\ \text{letter})$$

trong đó:
- `group_rank(group)` thuộc $\{0, 1, 2\}$: số nhỏ hơn xếp trước (**tăng dần**).
- `-row` (đảo dấu số hàng `row` từ $[1, 40]$ thành $[-40, -1]$): khi hàng `row` lớn hơn (gần cuối máy bay hơn), giá trị `-row` sẽ **nhỏ hơn** (ví dụ hàng `31` cho `-31 < -12` của hàng `12`), nên so sánh tăng dần theo `-row` chính xác là **giảm dần theo `row`**.
- `letter` thuộc `{'A', ..., 'F'}`: so sánh ký tự tăng dần `'A' < 'B' < ... < 'F'` (**tăng dần**).

Nhờ biểu diễn bằng tuple `(rank, -row, letter)`, phép so sánh `<` hoặc `>` mặc định của tuple trong Python so sánh từng phần tử từ trái sang phải, xử lý đồng nhất cả 3 tiêu chí mà không cần rẽ nhánh phức tạp.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

1. Tạo bản sao độc lập `result = [p[:] for p in passengers]` để không làm thay đổi thứ tự check-in ban đầu của `passengers`.
2. Nếu `len(result) <= 1`, trả về `result`.
3. Duyệt chỉ số `i` từ `1` đến `len(result) - 1`:
   - Gán `current = result[i]` và `current_key = boarding_key(current)`.
   - Khởi tạo `j = i - 1`.
   - Trong khi `j >= 0` và `boarding_key(result[j]) > current_key`:
     - Dịch phần tử lớn hơn sang phải: `result[j + 1] = result[j]`.
     - Giảm `j = j - 1`.
   - Chèn `current` vào vị trí đúng: `result[j + 1] = current`.
4. Trả về `result`.

*(Lưu ý: dùng phép so sánh ngặt `>` khi dịch phần tử giúp thuật toán giữ tính ổn định — nếu hai khóa bằng nhau thì người check-in trước vẫn đứng trước).*

### Lưu đồ thuật toán Insertion sort

```mermaid
flowchart TD
    Start(["Bắt đầu boarding_order(passengers)"]) --> Copy["result ← bản sao từng phần tử của passengers"]
    Copy --> InitI["i ← 1"]
    InitI --> CheckI{"i < len(result)?"}
    CheckI -- "Sai" --> Return(["Trả về result"])
    CheckI -- "Đúng" --> Pick["current ← result[i]; current_key ← boarding_key(current); j ← i - 1"]
    Pick --> CheckJ{"j >= 0 và boarding_key(result[j]) > current_key?"}
    CheckJ -- "Đúng" --> Shift["result[j + 1] ← result[j]; j ← j - 1"]
    Shift --> CheckJ
    CheckJ -- "Sai" --> Insert["result[j + 1] ← current; i ← i + 1"]
    Insert --> CheckI
```

### Chạy tay trên 6 khách mẫu (`make_passengers()`)

Danh sách ban đầu (chỉ số `0..5`) kèm khóa `(rank, -row, letter)`:
- `VJ1001` (`Thường`, `12C`) $\rightarrow (2, -12, \text{'C'})$
- `VJ1002` (`SkyBoss`, `2A`) $\rightarrow (1, -2, \text{'A'})$
- `VJ1003` (`Thường`, `31F`) $\rightarrow (2, -31, \text{'F'})$
- `VJ1004` (`Hỗ trợ đặc biệt`, `18B`) $\rightarrow (0, -18, \text{'B'})$
- `VJ1005` (`Thường`, `31A`) $\rightarrow (2, -31, \text{'A'})$
- `VJ1006` (`SkyBoss`, `1C`) $\rightarrow (1, -1, \text{'C'})$

Mảng ban đầu với phần đã xếp `result[0..0]`:
`[VJ1001] | VJ1002, VJ1003, VJ1004, VJ1005, VJ1006`

| Bước | `current` (`current_key`) | Các phép so sánh & dịch chuyển (`while`) | Vị trí chèn `j + 1` | Mảng `result` sau bước (gạch `\|` ngăn phần đã xếp) |
|---|---|---|---|---|
| **i = 1** | `VJ1002` `(1, -2, 'A')` | `j=0`: `(2,-12,'C') > (1,-2,'A')` (Đúng, khác nhóm `2 > 1`) $\rightarrow$ dịch `VJ1001` sang `[1]`, `j=-1` | `0` | `[VJ1002, VJ1001] \| VJ1003, VJ1004, VJ1005, VJ1006` |
| **i = 2** | `VJ1003` `(2, -31, 'F')` | `j=1`: `(2,-12,'C') > (2,-31,'F')` (Đúng, cùng nhóm `2`, `-12 > -31`) $\rightarrow$ dịch `VJ1001` sang `[2]`, `j=0`<br>`j=0`: `(1,-2,'A') > (2,-31,'F')` (Sai, `1 < 2`) $\rightarrow$ dừng | `1` | `[VJ1002, VJ1003, VJ1001] \| VJ1004, VJ1005, VJ1006` |
| **i = 3** | `VJ1004` `(0, -18, 'B')` | `j=2`: `(2,-12,'C') > (0,-18,'B')` $\rightarrow$ dịch `VJ1001` sang `[3]`<br>`j=1`: `(2,-31,'F') > (0,-18,'B')` $\rightarrow$ dịch `VJ1003` sang `[2]`<br>`j=0`: `(1,-2,'A') > (0,-18,'B')` $\rightarrow$ dịch `VJ1002` sang `[1]`, `j=-1` | `0` | `[VJ1004, VJ1002, VJ1003, VJ1001] \| VJ1005, VJ1006` |
| **i = 4** | `VJ1005` `(2, -31, 'A')` | `j=3`: `(2,-12,'C') > (2,-31,'A')` $\rightarrow$ dịch `VJ1001` sang `[4]`<br>`j=2`: `(2,-31,'F') > (2,-31,'A')` (Đúng, cùng nhóm `2`, cùng hàng `-31`, `'F' > 'A'`) $\rightarrow$ dịch `VJ1003` sang `[3]`<br>`j=1`: `(1,-2,'A') > (2,-31,'A')` (Sai, `1 < 2`) $\rightarrow$ dừng | `2` | `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001] \| VJ1006` |
| **i = 5** | `VJ1006` `(1, -1, 'C')` | `j=4`: `(2,-12,'C') > (1,-1,'C')` $\rightarrow$ dịch `VJ1001` sang `[5]`<br>`j=3`: `(2,-31,'F') > (1,-1,'C')` $\rightarrow$ dịch `VJ1003` sang `[4]`<br>`j=2`: `(2,-31,'A') > (1,-1,'C')` $\rightarrow$ dịch `VJ1005` sang `[3]`<br>`j=1`: `(1,-2,'A') > (1,-1,'C')` (Sai, cùng nhóm `1`, `-2 < -1` vì hàng `2` lên trước hàng `1`) $\rightarrow$ dừng | `2` | `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]` |

**Kết quả thứ tự lên máy bay cuối cùng**:
1. `VJ1004 | Hỗ trợ đặc biệt | ghế 18B`
2. `VJ1002 | SkyBoss | ghế 2A`
3. `VJ1006 | SkyBoss | ghế 1C`
4. `VJ1005 | Thường | ghế 31A`
5. `VJ1003 | Thường | ghế 31F`
6. `VJ1001 | Thường | ghế 12C`
