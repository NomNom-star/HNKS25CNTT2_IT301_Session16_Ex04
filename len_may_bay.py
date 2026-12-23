"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""
import unicodedata

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]

_SEAT_ERROR = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
_GROUP_ERROR = "Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường"
_TICKET_ERROR = "Mã vé phải có dạng VJ và 4 chữ số"


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    if not isinstance(text, str):
        raise ValueError(_SEAT_ERROR)

    cleaned = text.strip().upper()
    if len(cleaned) < 2 or len(cleaned) > 3:
        raise ValueError(_SEAT_ERROR)

    row_text, seat_letter = cleaned[:-1], cleaned[-1]
    # Chỉ chấp nhận chữ số ASCII để tránh ký tự số Unicode hoặc dấu +/- lọt qua int().
    if not (row_text.isascii() and row_text.isdigit()) or seat_letter not in "ABCDEF":
        raise ValueError(_SEAT_ERROR)

    row_number = int(row_text)
    if not 1 <= row_number <= 40:
        raise ValueError(_SEAT_ERROR)
    return row_number, seat_letter


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    if not isinstance(name, str):
        raise ValueError(_GROUP_ERROR)

    # Chuẩn hóa NFC và thu gọn khoảng trắng để so khớp ổn định trên tiếng Việt có dấu.
    normalized_name = " ".join(unicodedata.normalize("NFC", name).split()).lower()
    for index, group_name in enumerate(GROUPS):
        if unicodedata.normalize("NFC", group_name).lower() == normalized_name:
            return index
    raise ValueError(_GROUP_ERROR)


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    if not isinstance(ticket, str):
        raise ValueError(_TICKET_ERROR)

    normalized_ticket = ticket.strip().upper()
    if (
        len(normalized_ticket) != 6
        or not normalized_ticket.startswith("VJ")
        or not (normalized_ticket[2:].isascii() and normalized_ticket[2:].isdigit())
    ):
        raise ValueError(_TICKET_ERROR)

    for existing in passengers:
        if existing[0].strip().upper() == normalized_ticket:
            raise ValueError(f"Hành khách đã check-in: {normalized_ticket}")

    rank = group_rank(group)
    canonical_group = GROUPS[rank]

    row_number, seat_letter = parse_seat(seat)
    canonical_seat = f"{row_number}{seat_letter}"

    for existing in passengers:
        if existing[2].strip().upper() == canonical_seat:
            raise ValueError(f"Ghế {canonical_seat} đã có người")

    passengers.append([normalized_ticket, canonical_group, canonical_seat])
    return normalized_ticket


def boarding_key(passenger):
    """Tạo khóa so sánh (hạng_nhóm, -hàng_ghế, chữ_ghế) để xếp tăng dần."""
    rank = group_rank(passenger[1])
    row_number, seat_letter = parse_seat(passenger[2])
    # Đảo dấu hàng ghế để hàng lớn (cuối máy bay) nhỏ hơn khi so sánh tăng dần.
    return (rank, -row_number, seat_letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    result = [passenger[:] for passenger in passengers]
    for i in range(1, len(result)):
        current_passenger = result[i]
        current_key = boarding_key(current_passenger)
        j = i - 1
        # Dùng so sánh ngặt (>) để giữ thứ tự check-in nếu khóa bằng nhau.
        while j >= 0 and boarding_key(result[j]) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current_passenger
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    if not passengers:
        raise ValueError("Không còn khách chờ")

    total_waiting = len(passengers)
    if isinstance(k_text, bool) or not isinstance(k_text, (str, int)):
        raise ValueError(f"Số khách phải từ 1 đến {total_waiting}")

    if isinstance(k_text, int):
        count = k_text
    else:
        cleaned = k_text.strip()
        if not (cleaned.isascii() and cleaned.isdigit()):
            raise ValueError(f"Số khách phải từ 1 đến {total_waiting}")
        count = int(cleaned)

    if not 1 <= count <= total_waiting:
        raise ValueError(f"Số khách phải từ 1 đến {total_waiting}")

    ordered = boarding_order(passengers)
    boarded_tickets = [passenger[0] for passenger in ordered[:count]]
    boarded_set = set(boarded_tickets)

    # Cập nhật tại chỗ bằng slice để caller giữ cùng tham chiếu danh sách và bảo toàn thứ tự check-in.
    passengers[:] = [passenger for passenger in passengers if passenger[0] not in boarded_set]
    return boarded_tickets
