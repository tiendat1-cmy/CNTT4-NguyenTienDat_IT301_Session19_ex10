"""Bảng thi đua tài xế FUTA: xếp nhiều tiêu chí bằng sorted, key và tính ổn định."""
RULES = ("thi đua", "danh bạ")


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def valid_drivers(drivers):
    """Trả (list tài xế hợp lệ, list thông báo bỏ qua); điểm phải từ 0 đến 5, số chuyến không âm."""
    valid, messages = [], []
    for driver in drivers:
        code, _, trips, score = driver
        # Kiểm tra điểm trước, số chuyến sau: mỗi bản ghi lỗi chỉ báo một lần.
        if not 0 <= score <= 5:
            messages.append(f"Bỏ qua {code}: điểm {score}")
        elif trips < 0:
            messages.append(f"Bỏ qua {code}: số chuyến {trips}")
        else:
            valid.append(driver)
    return valid, messages


def rank_drivers(drivers, rule):
    """List mã tài xế theo quy tắc; quy tắc sai trả thông báo "Quy tắc không hợp lệ: ..."."""
    name_of_rule = normalize(rule)
    if name_of_rule not in RULES:
        return f"Quy tắc không hợp lệ: {rule}"

    if name_of_rule == "thi đua":
        # Khóa: điểm giảm dần, số chuyến giảm dần (đổi dấu), mã tăng dần.
        ranked = sorted(drivers, key=lambda d: (-d[3], -d[2], d[0]))
    else:
        # Lượt 1: khóa phụ là mã, tăng dần.
        by_code = sorted(drivers, key=lambda d: d[0])
        # Lượt 2: khóa chính là tên, giảm dần; sorted ổn định nên cùng tên vẫn theo mã.
        ranked = sorted(by_code, key=lambda d: d[1], reverse=True)

    return [d[0] for d in ranked]


def board(drivers, rule, k):
    """Bảng k dòng "1. TX098 Hưng 4.9 điểm, 61 chuyến" sau khi bỏ bản ghi lỗi, rồi các dòng "Bỏ qua ..."."""
    valid, messages = valid_drivers(drivers)
    codes = rank_drivers(valid, rule)
    if isinstance(codes, str):  # quy tắc sai
        return [codes]

    driver_by_code = {d[0]: d for d in valid}
    lines = []
    # max(k, 0): k âm không được cắt ngược từ cuối list.
    for position, code in enumerate(codes[:max(k, 0)], start=1):
        _, name, trips, score = driver_by_code[code]
        lines.append(f"{position}. {code} {name} {score} điểm, {trips} chuyến")
    return lines + messages


if __name__ == "__main__":
    drivers = [("TX204", "Minh", 52, 4.8), ("TX117", "Khang", 61, 4.9), ("TX309", "Long", 48, 4.8),
               ("TX150", "Minh", 52, 4.8), ("TX221", "Tâm", 40, 4.6), ("TX098", "Hưng", 61, 4.9),
               ("TX999", "Phúc", 30, 5.5)]
    print("\n".join(board(drivers, "Thi đua", 4)))
    print("Danh bạ:", rank_drivers(valid_drivers(drivers)[0], " danh bạ "))
    print(board(drivers, "doanh thu", 3))
    print(len(board(drivers, "thi đua", 0)), len(board(drivers, "thi đua", 99)))    