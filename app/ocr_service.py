import logging
import tempfile
import os

from app.config import Config

logger = logging.getLogger(__name__)


def recognize_plate(image_data):
    """识别车牌号

    Args:
        image_data: 图片字节数据

    Returns:
        str|None: 识别的车牌号字符串，失败时返回 None
    """
    engine = Config.OCR_ENGINE
    logger.info(f"使用 {engine} 引擎进行车牌识别")

    try:
        if engine == "hyperlpr3":
            return _recognize_hyperlpr3(image_data)
        elif engine == "paddleocr":
            return _recognize_paddleocr(image_data)
        else:
            logger.error(f"不支持的 OCR 引擎: {engine}")
            return None
    except Exception as e:
        logger.error(f"车牌识别异常: {e}")
        return None


def _recognize_hyperlpr3(image_data):
    """使用 HyperLPR3 识别车牌

    Args:
        image_data: 图片字节数据

    Returns:
        str|None: 识别的车牌号
    """
    try:
        import hyperlpr3

        # 将字节数据写入临时文件
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp.write(image_data)
            tmp_path = tmp.name

        try:
            result = hyperlpr3.PlateRecognizer(tmp_path)
            if result and len(result) > 0:
                # result 格式: [(车牌号, 置信度, 位置), ...]
                # 取置信度最高的结果
                best = max(result, key=lambda x: x[1] if len(x) > 1 else 0)
                plate_number = best[0]
                logger.info(f"HyperLPR3 识别成功: {plate_number}")
                return plate_number
            else:
                logger.warning("HyperLPR3 未识别到车牌")
                return None
        finally:
            os.unlink(tmp_path)
    except ImportError:
        logger.error("hyperlpr3 未安装，请执行: pip install hyperlpr3")
        return None


def _recognize_paddleocr(image_data):
    """使用 PaddleOCR 识别车牌

    Args:
        image_data: 图片字节数据

    Returns:
        str|None: 识别的车牌号
    """
    try:
        from paddleocr import PaddleOCR

        ocr = PaddleOCR(use_angle_cls=True, lang="ch")

        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp.write(image_data)
            tmp_path = tmp.name

        try:
            result = ocr.ocr(tmp_path, cls=True)
            if result and len(result) > 0 and len(result[0]) > 0:
                # 提取所有识别文本
                texts = [line[1][0] for line in result[0] if len(line) > 1]
                # 尝试找到车牌格式的文本
                for text in texts:
                    if _is_plate_format(text):
                        logger.info(f"PaddleOCR 识别成功: {text}")
                        return text
                # 如果没有找到车牌格式，返回第一个文本
                if texts:
                    logger.info(f"PaddleOCR 识别结果(非标准车牌格式): {texts[0]}")
                    return texts[0]
                logger.warning("PaddleOCR 未识别到文本")
                return None
            else:
                logger.warning("PaddleOCR 未识别到内容")
                return None
        finally:
            os.unlink(tmp_path)
    except ImportError:
        logger.error("paddleocr 未安装，请执行: pip install paddleocr paddlepaddle")
        return None


def _is_plate_format(text):
    """判断文本是否符合车牌号格式

    Args:
        text: 待判断的文本

    Returns:
        bool: 是否符合车牌号格式
    """
    if not text or len(text) < 7:
        return False
    # 简单判断：包含汉字或字母开头，后跟字母数字混合
    import re
    pattern = r"^[\u4e00-\u9fa5][A-Z][A-Z0-9]{5,6}$"
    return bool(re.match(pattern, text))
