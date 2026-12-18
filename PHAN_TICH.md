# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn (add_order, parse_items) | phone_text (str), items_text (str) | Đã tạo đơn DTxxxx. (bỏ khoảng trắng trong SĐT; mã thuốc tự in hoa; số lượng 1 đến 10) | SĐT sai: Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0. Bẫy 1 (thuốc lặp khác kiểu như PARA x1, VITC x2, para x3): Lỗi: Thuốc lặp trong đơn: PARA. Bẫy 2 (thiếu x, số lượng 0 hoặc 11, mã quá ngắn/dài, ký tự lạ, dòng rỗng giữa hai dấu phẩy): Lỗi: Dòng thuốc sai dạng: <phần sai>. Bẫy 3: đơn lỗi không tăng bộ đếm next |
| 2.1. Tra cứu - Danh sách đơn (orders_of) | phone_text (str), lựa chọn menu phụ "1" (str) | Các đơn: DT0001, DT0003 (đúng thứ tự tạo; Bẫy 5: tra bằng dict by_phone không duyệt toàn bộ đơn) | SĐT sai: Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0. Khách chưa có đơn hoặc Bẫy 4 (đã hủy hết đơn): Lỗi: Khách <số> chưa có đơn |
| 2.2. Tra cứu - Thuốc mua nhiều nhất (top_medicine) | phone_text (str), lựa chọn menu phụ "2" (str) | Mua nhiều nhất: <MÃ> (<TỔNG>) (cộng số lượng qua mọi đơn của khách; bằng nhau lấy thuốc xuất hiện trước) | SĐT sai hoặc khách chưa có đơn/đã hủy hết đơn (Bẫy 4): báo lỗi tương tự 2.1. Nhập lựa chọn menu phụ khác 1/2: Lựa chọn không hợp lệ. |
| 3. Hủy đơn (cancel_order) | order_text (str) | Đã hủy đơn của khách <số>. (chuẩn hóa khoảng trắng và chữ in hoa cho mã đơn; xóa khỏi orders và by_phone) | Không tồn tại hoặc Bẫy 4 (hủy lại đơn đã hủy): Lỗi: Không có đơn <MÃ> |
| 4. Thoát | Lựa chọn menu chính "4" (str) | Đang lưu <số đơn hiện có> đơn. Tạm biệt! rồi dừng vòng lặp | Nhập lựa chọn menu chính ngoài 1-4: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4. (chương trình không dừng) |

## 2. Luồng chương trình

1. Khởi tạo sổ mẫu book = make_book() gồm 3 dict/khóa: orders (ánh xạ mã đơn -> thông tin đơn), by_phone (ánh xạ SĐT chuẩn -> list mã đơn theo thứ tự tạo), next (số nguyên bắt đầu từ 4 sau 3 đơn mẫu).
2. Lặp vô hạn:
   a. Gọi show_menu() để in menu chính.
   b. Đọc choice = input("Chọn chức năng (1-4): ").strip().
   c. Nếu choice == "1": nhập phone_text, items_text; gọi add_order(book, phone_text, items_text):
      - Chuẩn hóa và kiểm tra SĐT (bỏ khoảng trắng, đủ 10 chữ số ASCII, bắt đầu bằng 0).
      - Tách items_text theo dấu phẩy; với từng phần, kiểm tra regex ([A-Za-z0-9]{2,8})\s+[xX](\d+) và 1 <= số lượng <= 10; kiểm tra mã thuốc (in hoa) trong set seen để chặn trùng.
      - Nếu hợp lệ: tạo mã DTxxxx từ next, tăng next thêm 1, ghi vào orders và by_phone.setdefault(phone, []).append(order_id), in Đã tạo đơn DTxxxx.
      - Nếu phát sinh ValueError: in Lỗi: <thông báo>.
   d. Nếu choice == "2": nhập phone_text, in menu phụ, đọc sub_choice:
      - Nếu sub_choice == "1": gọi orders_of(book, phone_text), in danh sách mã đơn cách nhau bởi dấu phẩy.
      - Nếu sub_choice == "2": gọi top_medicine(book, phone_text), cộng dồn số lượng vào dict totals (giữ thứ tự xuất hiện đầu tiên), tìm tổng lớn nhất với điều kiện > chặt, in Mua nhiều nhất: <MÃ> (<TỔNG>).
      - Khác "1", "2": in Lựa chọn không hợp lệ.
      - Bắt ValueError: in Lỗi: <thông báo>.
   e. Nếu choice == "3": nhập order_text; gọi cancel_order(book, order_text):
      - Chuẩn hóa mã đơn (strip().upper()), lấy và xóa bằng orders.pop(order_id, None).
      - Nếu không có: báo ValueError("Không có đơn <MÃ>").
      - Nếu có: xóa order_id khỏi by_phone[phone]; nếu danh sách đơn của khách rỗng thì xóa luôn khóa phone khỏi by_phone; in Đã hủy đơn của khách <số>.
   f. Nếu choice == "4": in Đang lưu <len(orders)> đơn. Tạm biệt! và break thoát vòng lặp.
   g. Các giá trị khác: in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.

## 3. Hai dict sau từng thao tác

| Thao tác | orders | by_phone |
|---|---|---|
| Khởi tạo make_book() (next = 4) | {'DT0001': {'phone': '0912345678', 'items': [('PARA', 2), ('VITC', 1)]}, 'DT0002': {'phone': '0987654321', 'items': [('AMOX', 1)]}, 'DT0003': {'phone': '0912345678', 'items': [('VITC', 3)]}} | {'0912345678': ['DT0001', 'DT0003'], '0987654321': ['DT0002']} |
| Màn hình mẫu 1: Tra cứu 0912345678 -> 1 (Danh sách đơn) | Không đổi (vẫn 3 đơn DT0001, DT0002, DT0003; next = 4) | Không đổi: {'0912345678': ['DT0001', 'DT0003'], '0987654321': ['DT0002']} |
| Màn hình mẫu 2: Tra cứu 0912345678 -> 2 (Thuốc mua nhiều nhất) | Không đổi (vẫn 3 đơn; trả VITC (4)) | Không đổi |
| Màn hình mẫu 3: Tạo đơn 0987654321, PARA x1, VITC x2, para x3 | Không đổi (từ chối do trùng PARA; next vẫn là 4) | Không đổi |
| Màn hình mẫu 4: Tạo đơn 0987654321, AMOX 2 | Không đổi (từ chối do sai dạng AMOX 2; next vẫn là 4) | Không đổi |
| Kịch bản kiểm tra tiếp: Tạo đơn 0987 654 321, AMOX x2 (next = 5) | Thêm 'DT0004': {'phone': '0987654321', 'items': [('AMOX', 2)]} | {'0912345678': ['DT0001', 'DT0003'], '0987654321': ['DT0002', 'DT0004']} |
| Kịch bản kiểm tra tiếp: Hủy đơn dt0001 (next vẫn là 5) | Xóa 'DT0001'; còn DT0002, DT0003, DT0004 | {'0912345678': ['DT0003'], '0987654321': ['DT0002', 'DT0004']} |
| Kịch bản kiểm tra tiếp: Hủy đơn DT0009 (không tồn tại) | Không đổi (còn 3 đơn; next vẫn là 5) | Không đổi |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

- Vì sao tạo mã đơn sau khi đã kiểm tra xong dữ liệu:
  - Nếu lấy và tăng book["next"] trước khi gọi _normalize_phone() và parse_items(), mọi đơn lỗi (sai SĐT, dòng thuốc sai dạng, thuốc lặp) đều làm bộ đếm bị tăng oan, gây nhảy số/hụt mã đơn (ví dụ từ DT0003 nhảy thẳng lên DT0006).
  - Trong nghiệp vụ nhà thuốc và kế toán, mã đơn phải liền mạch để dễ đối soát và kiểm toán; kiểm tra hợp lệ toàn bộ trước rồi mới cấp mã DTxxxx và tăng next giúp trạng thái sổ không bao giờ bị sửa dở dang khi xảy ra ngoại lệ ValueError.

- So sánh độ phức tạp Big-O (gọi n là tổng số đơn của cả chuỗi nhà thuốc, k là số đơn của một khách, s là số dòng thuốc trung bình trong một đơn):
  - Duyệt list toàn bộ đơn (bản cũ): mỗi lần tra đơn của một khách phải kiểm tra lần lượt cả n đơn -> O(n). Với 30.000 đơn và 3.000 lần tra, số phép kiểm tra lên tới 30.000 × 3.000 = 90.000.000 lần.
  - Tra bằng dict by_phone (orders_of): tra khóa số điện thoại trên bảng băm mất trung bình O(1) (tổng chi phí trả bản sao list là O(k) với k rất nhỏ so với n). Với 30.000 đơn của 3.000 khách (trung bình k = 10 đơn/khách), 3.000 lần tra chỉ thực hiện 3.000 lượt băm khóa và trả tổng cộng 30.000 mã đơn, chạy rất nhanh trong giới hạn 3 giây.
  - Các hàm còn lại:
    - add_order: trung bình O(s) nhờ dùng set kiểm tra thuốc lặp O(1)/dòng và setdefault trên dict O(1) (bộ nhớ phụ O(s) cho mỗi đơn).
    - top_medicine: trung bình O(k × s) vì chỉ duyệt các đơn của riêng khách đó và cộng dồn vào dict totals (không phụ thuộc n).
    - cancel_order: trung bình O(k) vì orders.pop() mất O(1) trung bình và order_list.remove() chỉ duyệt k đơn của riêng khách đó.