from app.config import Config


def validate_file(file_storage):
    """校验上传的文件

    Args:
        file_storage: Flask FileStorage 对象

    Returns:
        tuple[bool, str|None]: (是否合法, 错误信息)
    """
    if file_storage is None or file_storage.filename == "":
        return False, "请上传图片"

    # 检查文件扩展名
    filename = file_storage.filename
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in Config.ALLOWED_EXTENSIONS:
        return False, "仅支持 JPG/PNG 格式的图片"

    # 检查文件大小
    file_storage.seek(0, 2)  # 移动到文件末尾
    file_size = file_storage.tell()
    file_storage.seek(0)  # 重置到文件开头
    if file_size > Config.MAX_FILE_SIZE:
        return False, "图片大小不能超过 10MB"

    return True, None


def validate_digits(digits):
    """校验车牌数字字符串

    Args:
        digits: 数字字符串

    Returns:
        tuple[bool, str|None]: (是否合法, 错误信息)
    """
    if not digits:
        return False, "请先输入或上传车牌号"

    if not digits.isdigit():
        return False, "车牌数字格式错误"

    if len(digits) < 1 or len(digits) > 6:
        return False, "车牌数字长度超出限制"

    return True, None


def validate_target(target):
    """校验目标数字

    Args:
        target: 目标数字

    Returns:
        tuple[bool, str|None]: (是否合法, 错误信息)
    """
    try:
        target_int = int(target)
    except (ValueError, TypeError):
        return False, "目标数字必须为整数"

    if target_int < Config.TARGET_MIN or target_int > Config.TARGET_MAX:
        return False, "目标数字超出范围"

    return True, None
