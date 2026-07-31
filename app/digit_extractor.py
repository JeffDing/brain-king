import re


def extract_digits(plate_number):
    """从车牌号文本中提取纯数字字符序列

    Args:
        plate_number: 车牌号字符串，如 "京A12345"

    Returns:
        str: 提取的数字字符串，如 "12345"；无数字时返回空字符串
    """
    if not plate_number:
        return ""

    digits = re.findall(r"\d", plate_number)
    return "".join(digits)
