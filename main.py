# (1) Phân tích Thiết kế (Code Review & Architecture)
# Tại sao point_value_vnd lại được đặt làm Class Attribute thay vì Instance Attribute? Nếu khai báo nó trong hàm __init__ (với self) thì hệ thống sẽ gặp rắc rối gì ở Chức năng số 5?

# point_value_vnd là quy định chung của toàn bộ hệ thống, áp dụng thống nhất cho tất cả các thẻ. Nếu đặt làm Instance Attribute trong __init__, mỗi thẻ sẽ tự lưu một bản sao tỷ giá riêng. Khi chức năng 5 yêu cầu cập nhật tỷ giá mới, hệ thống sẽ phải lặp qua hàng ngàn thẻ đang có để cập nhật từng thẻ một (rất kém hiệu quả và dễ gây lỗi không đồng bộ). Khi đặt làm Class Attribute, ta chỉ cần thay đổi biến này ở cấp độ class một lần duy nhất, toàn bộ thẻ sẽ tự động áp dụng theo tỷ giá mới ngay lập tức.

# Tại sao is_valid_card_id lại nên dùng @staticmethod? Có bắt buộc phải khởi tạo (tạo object) một thẻ rồi mới kiểm tra định dạng mã thẻ được không?

# Việc kiểm tra định dạng thẻ là một thao tác logic diễn ra trước khi quyết định có tạo thẻ mới hay không. Không bắt buộc và cũng không nên khởi tạo một object rồi mới tiến hành kiểm tra, vì nếu mã thẻ sai, việc tạo object sẽ gây lãng phí bộ nhớ vô ích. Sử dụng @staticmethod cho phép gọi hàm trực tiếp từ class (MemberCard.is_valid_card_id) như một công cụ hỗ trợ độc lập mà không cần phải khởi tạo thẻ.

# Tính Đóng gói (Encapsulation) thông qua Name Mangling (__points) đã giải quyết bài toán bảo mật nào của cửa hàng?

# Nó ngăn chặn việc dữ liệu điểm bị can thiệp, gán đè trực tiếp (ví dụ: card.points = 1000) hay việc nhập điểm âm một cách vô lý từ bên ngoài. Mọi sự thay đổi về điểm số giờ đây bắt buộc phải đi qua các hàm nghiệp vụ được kiểm soát chặt chẽ là earn_points và redeem_points, qua đó giải quyết triệt để bài toán gian lận điểm số của cửa hàng.

class MemberCard:
    point_value_vnd = 1000

    def __init__(self, card_id, name):
        self.card_id = card_id
        self.name = name
        self.__points = 0
        self.__tier = "Standard"

    @property
    def points(self):
        return self.__points

    @property
    def tier(self):
        return self.__tier

    @staticmethod
    def is_valid_card_id(card_id):
        return len(card_id) == 4 and card_id.startswith("RC") and card_id[2:].isdigit()

    def earn_points(self, bill_amount):
        earned = int(bill_amount // 10000)
        if earned > 0:
            self.__points += earned
            if self.__points >= 100 and self.__tier != "VIP":
                self.__tier = "VIP"
                return earned, True
        return earned, False

    def redeem_points(self, points_to_use):
        if 0 < points_to_use <= self.__points:
            self.__points -= points_to_use
            return points_to_use * self.point_value_vnd
        return -1

    @classmethod
    def update_point_value(cls, new_value):
        if new_value > 0:
            cls.point_value_vnd = new_value


cards_database = []

def find_card(card_id):
    for card in cards_database:
        if card.card_id == card_id:
            return card
    return None

while True:
    print("\n===== HỆ THỐNG THẺ THÀNH VIÊN RIKKEI COFFEE =====")
    print("1. Xem danh sách thẻ thành viên")
    print("2. Đăng ký thẻ mới")
    print("3. Khách mua hàng (Tích điểm)")
    print("4. Khách dùng điểm (Đổi ưu đãi)")
    print("5. Cập nhật tỷ giá quy đổi điểm (Hệ thống)")
    print("6. Thoát chương trình")
    print("======================================================")
    
    choice = input("Chọn chức năng (1-6): ")
    
    if choice == '1':
        if not cards_database:
            print("Danh sách thẻ trống.")
        else:
            for i, card in enumerate(cards_database, 1):
                print(f"{i}. Mã: {card.card_id} | Tên: {card.name.ljust(15)} | Điểm: {card.points} | Hạng: {card.tier}")
                
    elif choice == '2':
        print("\n--- ĐĂNG KÝ THẺ THÀNH VIÊN MỚI ---")
        card_id = input("Nhập mã thẻ: ")
        
        if not MemberCard.is_valid_card_id(card_id):
            print("Mã thẻ không hợp lệ! (Phải có định dạng RCxx, ví dụ: RC01).")
            continue
            
        if find_card(card_id):
            print("\nMã thẻ đã tồn tại trong hệ thống!\nVui lòng kiểm tra lại.")
            continue
            
        name = input("Nhập tên khách hàng: ")
        new_card = MemberCard(card_id, name)
        cards_database.append(new_card)
        
        print("\nĐăng ký thẻ thành viên thành công!")
        print(f"Mã thẻ: {new_card.card_id}")
        print(f"Tên khách hàng: {new_card.name.title()}")
        print(f"Điểm ban đầu: {new_card.points}")
        print(f"Hạng thẻ: {new_card.tier}")
        
    elif choice == '3':
        print("\n--- KHÁCH MUA HÀNG - TÍCH ĐIỂM ---")
        card_id = input("Nhập mã thẻ: ")
        card = find_card(card_id)
        
        if not card:
            print("Không tìm thấy mã thẻ.")
            continue
            
        try:
            bill_amount = float(input("Nhập tổng tiền hóa đơn: "))
        except ValueError:
            print("Dữ liệu tiền không hợp lệ.")
            continue
            
        earned, is_upgraded = card.earn_points(bill_amount)
        
        print(f"\nKhách hàng: {card.name.title()}")
        print(f"Hóa đơn: {int(bill_amount):,} VNĐ")
        print(f"Số điểm được tích: {earned}")
        print(f"Tổng điểm hiện tại: {card.points}")
        
        if is_upgraded:
            print("\nChúc mừng! Khách hàng đã được nâng hạng lên VIP.")
        else:
            print(f"Hạng thẻ hiện tại: {card.tier}")
            
    elif choice == '4':
        print("\n--- KHÁCH DÙNG ĐIỂM - ĐỔI ƯU ĐÃI ---")
        card_id = input("Nhập mã thẻ: ")
        card = find_card(card_id)
        
        if not card:
            print("Không tìm thấy mã thẻ.")
            continue
            
        try:
            points_to_use = int(input("Nhập số điểm muốn sử dụng: "))
        except ValueError:
            print("Số điểm không hợp lệ.")
            continue
            
        old_points = card.points
        discount = card.redeem_points(points_to_use)
        
        if discount == -1:
            print("\nKhông thể đổi điểm!")
            print("Số điểm muốn sử dụng vượt quá số điểm hiện có.")
            print(f"Điểm hiện tại của khách: {old_points}")
            print("Điểm cũ được giữ nguyên:")
            print(f"Số điểm sau giao dịch: {card.points}")
        else:
            print(f"\nĐã trừ {points_to_use} điểm.")
            print(f"Khách hàng được giảm giá {discount:,} VNĐ vào hóa đơn!")
            print(f"Số điểm còn lại: {card.points}")
            print(f"Hạng thẻ hiện tại: {card.tier}")
            
    elif choice == '5':
        print("\n--- CẬP NHẬT TỶ GIÁ QUY ĐỔI ĐIỂM ---")
        print(f"Tỷ giá hiện tại: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
        try:
            new_rate = int(input("Nhập tỷ giá mới cho 1 điểm: "))
        except ValueError:
            print("Tỷ giá không hợp lệ.")
            continue
            
        MemberCard.update_point_value(new_rate)
        print("\nCập nhật tỷ giá thành công!")
        print(f"Tỷ giá mới: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
        
    elif choice == '6':
        print("\nCảm ơn bạn đã sử dụng hệ thống thẻ thành viên Rikkei Coffee!")
        break
        
    else:
        print("\nLựa chọn không hợp lệ. Vui lòng chọn từ 1-6.")