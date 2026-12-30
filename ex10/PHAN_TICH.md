# Phân tích và thiết kế: bảng thi đua tài xế

Tài xế: tuple `(mã: str, tên: str, số_chuyến: int, điểm: float)`.

## 1. Input / Output


| Hàm            | Đầu vào                          | Trả về khi hợp lệ                                          | Trả về trong các bẫy                                                                                                                                   |
| --------------- | ----------------------------------- | -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `valid_drivers` | `drivers: list[tuple]`              | `(list hợp lệ, [])`, giữ thứ tự gốc                      | Bản ghi lỗi bị loại, thêm`Bỏ qua <mã>: điểm <x>` hoặc `Bỏ qua <mã>: số chuyến <n>`. Lỗi cả hai thì chỉ báo điểm (bẫy 3)              |
| `rank_drivers`  | `drivers: list[tuple]`, `rule: str` | `list[str]` mã theo quy tắc                                  | Hoa/thừa khoảng trắng vẫn nhận; sai thì`Quy tắc không hợp lệ: <rule>`; bằng nhau xét tiếp khóa phụ; không sửa list gốc (bẫy 1, 2, 4, 5) |
| `board`         | `drivers`, `rule`, `k: int`         | `list[str]`: k dòng xếp hạng, sau đó các dòng `Bỏ qua` | Quy tắc sai: list một dòng thông báo;`k <= 0`: chỉ còn dòng `Bỏ qua`; k quá lớn: lấy hết (bẫy 3, 4)                                          |

Giả định: `rank_drivers` nhận dữ liệu đã lọc; việc lọc do `board` hoặc bên gọi thực hiện.

## 2. Khóa cho quy tắc thi đua (một lượt)

```python
key=lambda d: (-d[3], -d[2], d[0])   # điểm giảm, số chuyến giảm, mã tăng
```

Điểm và số chuyến là số, nên đổi dấu sẽ đảo chiều riêng từng thành phần. Mã giữ nguyên nên vẫn tăng dần. Không dùng `reverse=True` vì nó đảo cả ba thành phần.

## 3. Danh bạ bằng hai lượt

Chuỗi không đổi dấu được. Vì `sorted` ổn định, xếp **khóa phụ trước, khóa chính sau**: khi trùng tên, thứ tự mã từ lượt 1 được giữ nguyên (kể cả với `reverse=True`).

Đề không cho tên của TX221 và TX309. Theo kết quả mẫu: tên TX221 > "Minh" > tên TX309 > "Khang" > "Hưng".


| Lượt | Khóa                  | Thứ tự sau lượt                      |
| ------ | ---------------------- | ---------------------------------------- |
| 1      | `d[0]`, tăng dần     | TX098, TX117, TX150, TX204, TX221, TX309 |
| 2      | `d[1]`, `reverse=True` | TX221, TX150, TX204, TX309, TX117, TX098 |

**Cách sai:** một lượt với khóa `(tên, mã)` và `reverse=True` cho TX221, **TX204, TX150**, TX309, TX117, TX098. Hai tài xế Minh bị đảo mã.

## 4. Giải thuật board

- **B1.** Chuẩn hóa `rule` bằng `normalize`.
- **B2.** Nếu quy tắc sai, trả `["Quy tắc không hợp lệ: <rule>"]`.
- **B3.** Tách dữ liệu bằng `valid_drivers`.
- **B4.** Xếp list hợp lệ theo quy tắc (tạo list mới).
- **B5.** Lấy `max(k, 0)` phần tử đầu. Cần chặn số âm vì `[:-1]` vẫn trả về dữ liệu.
- **B6.** Định dạng `i. mã tên điểm điểm, n chuyến`, đánh số từ 1.
- **B7.** Nối các dòng `Bỏ qua` và trả về.

```mermaid
flowchart TD
    S([Bắt đầu]) --> N[Chuẩn hóa rule]
    N --> C{Quy tắc hợp lệ?}
    C -- Không --> E[Trả list thông báo lỗi]
    C -- Có --> V[Lọc: hợp lệ và thông báo]
    V --> R[Xếp theo quy tắc]
    R --> K[Lấy max k, 0 dòng đầu]
    K --> F[Định dạng và nối dòng Bỏ qua]
    F --> X([Trả kết quả])
    E --> X
```

## 5. Bộ dữ liệu thử

Ký hiệu:

- A = `("TX098","Hưng",61,4.9)`
- B = `("TX117","Khang",61,4.9)`
- C = `("TX204","Minh",52,4.8)`
- D = `("TX150","Minh",52,4.8)`
- E = `("TX999","X",10,5.5)`
- F = `("TX888","Y",-2,4.0)`

> Cột "chạy thật" lấy từ **bản cài đặt tạm theo thiết kế này**, chưa phải từ `thi_dua_tai_xe.py`. Cần chạy lại sau khi hoàn thành code.


| Bẫy | Đầu vào                           | Kết quả mong đợi                                                    | Kết quả chạy thật               |
| ---- | ------------------------------------ | ----------------------------------------------------------------------- | ----------------------------------- |
| 1    | `rank_drivers([B,A], "thi đua")`    | `['TX098','TX117']`                                                     | Đúng như mong đợi              |
| 1    | `rank_drivers([C,D], "thi đua")`    | `['TX150','TX204']`                                                     | Đúng như mong đợi              |
| 2    | `rank_drivers([C,D,A], "danh bạ")`  | `['TX150','TX204','TX098']`                                             | Đúng như mong đợi              |
| 3    | `valid_drivers([E,A,F])`             | `([A], ['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2'])` | Đúng như mong đợi              |
| 4    | `rank_drivers([B,A], "  THI ĐUA ")` | `['TX098','TX117']`                                                     | Đúng như mong đợi              |
| 4    | `board([A], "doanh thu", 3)`         | `['Quy tắc không hợp lệ: doanh thu']`                               | Đúng như mong đợi              |
| 4    | `board([A,E], "thi đua", 0)`        | `['Bỏ qua TX999: điểm 5.5']`                                         | Đúng như mong đợi              |
| 4    | `board([B,A], "thi đua", 99)`       | 2 dòng: TX098 rồi TX117                                               | Đúng như mong đợi              |
| 5    | 5.000 tài xế,`"danh bạ"`          | Dưới 1 giây, list không đổi                                       | Khoảng 0,001 giây, list khong doi |

## 6. Độ phức tạp


| Hàm                                | Thời gian                                               | Bộ nhớ phụ |
| ----------------------------------- | -------------------------------------------------------- | ------------- |
| `rank_drivers`, thi đua (1 lượt) | O(n log n)                                               | O(n)          |
| `rank_drivers`, danh bạ (2 lượt) | O(n log n)                                               | O(n)          |
| `board`                             | O(n log n), gồm lọc O(n) và định dạng O(min(k, n)) | O(n)          |

Độ dài mã và tên được coi là nhỏ, nên mỗi phép so sánh là O(1).
