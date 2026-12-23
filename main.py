"""Chương trình menu dòng lệnh thứ tự lên máy bay Vietjet Air. Chạy: python main.py"""
from len_may_bay import make_passengers, check_in, boarding_order, board


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETJET AIR - THỨ TỰ LÊN MÁY BAY =====")
    print("1. Xem thứ tự lên máy bay")
    print("2. Check-in hành khách")
    print("3. Mời khách lên máy bay")
    print("4. Thoát")


def _show_boarding_order(passengers):
    """Hiển thị danh sách thứ tự lên máy bay hiện tại."""
    ordered = boarding_order(passengers)
    if not ordered:
        print("Không còn khách chờ")
        return
    for index, (ticket, group, seat) in enumerate(ordered, start=1):
        print(f"{index}. {ticket} | {group} | ghế {seat}")


def _handle_check_in(passengers):
    """Đọc thông tin check-in từ người dùng và thêm hành khách vào danh sách chờ."""
    ticket = input("Mã vé: ")
    group = input("Nhóm (Hỗ trợ đặc biệt / SkyBoss / Thường): ")
    seat = input("Ghế: ")
    try:
        normalized_ticket = check_in(passengers, ticket, group, seat)
        print(f"Đã check-in {normalized_ticket}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def _handle_board(passengers):
    """Đọc số lượng khách cần mời và gọi họ lên máy bay."""
    if not passengers:
        print("Không còn khách chờ")
        return
    k_text = input(f"Số khách muốn mời (1-{len(passengers)}): ")
    try:
        boarded_tickets = board(passengers, k_text)
        print(f"Mời lên máy bay: {', '.join(boarded_tickets)}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def main():
    """Vòng lặp menu; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    passengers = make_passengers()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "1":
                _show_boarding_order(passengers)
            elif choice == "2":
                _handle_check_in(passengers)
            elif choice == "3":
                _handle_board(passengers)
            elif choice == "4":
                print(f"Còn {len(passengers)} khách chờ. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except EOFError:
            print()
            print(f"Còn {len(passengers)} khách chờ. Tạm biệt!")
            break


if __name__ == "__main__":
    main()
