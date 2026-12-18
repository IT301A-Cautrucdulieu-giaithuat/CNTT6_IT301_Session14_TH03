"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""
import re

ITEM_PATTERN = re.compile(r"([A-Za-z0-9]{2,8})\s+[xX](\d+)")


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def _normalize_phone(phone_text):
    """Loại khoảng trắng và kiểm tra số điện thoại gồm 10 chữ số ASCII, bắt đầu bằng 0."""
    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.startswith("0") or not (phone.isascii() and phone.isdigit()):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    seen = set()  # Dùng set để kiểm tra thuốc lặp với chi phí trung bình O(1) mỗi dòng
    items = []
    for raw_part in text.split(","):
        part = raw_part.strip()
        match = ITEM_PATTERN.fullmatch(part)  # Bắt buộc dạng "MÃ xSỐ", tránh cắt nhầm chữ X trong mã như AMOX
        if not match:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        med_code = match.group(1).upper()
        quantity = int(match.group(2))
        if not (1 <= quantity <= 10):
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        if med_code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {med_code}")
        seen.add(med_code)
        items.append((med_code, quantity))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    phone = _normalize_phone(phone_text)
    items = parse_items(items_text)
    order_id = f"DT{book['next']:04d}"  # Chỉ cấp mã sau khi mọi dữ liệu đã hợp lệ
    book["next"] += 1
    book["orders"][order_id] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)  # Gom mã đơn theo khách, tra trung bình O(1)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _normalize_phone(phone_text)
    order_ids = book["by_phone"].get(phone)  # Tra trực tiếp trong dict theo số điện thoại, không duyệt toàn bộ đơn
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(order_ids)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    order_ids = orders_of(book, phone_text)
    totals = {}  # dict giữ thứ tự xuất hiện đầu tiên của từng mã thuốc
    for order_id in order_ids:
        for med_code, quantity in book["orders"][order_id]["items"]:
            totals[med_code] = totals.get(med_code, 0) + quantity
    best_code = None
    best_qty = -1
    for med_code, total_qty in totals.items():
        if total_qty > best_qty:  # So sánh > chặt để giữ thuốc xuất hiện trước khi bằng nhau
            best_code = med_code
            best_qty = total_qty
    return (best_code, best_qty)


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = order_text.strip().upper()
    order = book["orders"].pop(order_id, None)  # Xóa khỏi bảng đơn, trung bình O(1)
    if order is None:
        raise ValueError(f"Không có đơn {order_id}")
    phone = order["phone"]
    order_list = book["by_phone"].get(phone)
    if order_list is not None and order_id in order_list:
        order_list.remove(order_id)
        if not order_list:
            del book["by_phone"][phone]  # Xóa khóa rỗng khi khách không còn đơn nào
    return phone