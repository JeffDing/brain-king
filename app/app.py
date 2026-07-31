import os
import logging

from flask import Flask, render_template, request, jsonify

from app.config import Config
from app.validators import validate_file, validate_digits, validate_target
from app.digit_extractor import extract_digits
from app.ocr_service import recognize_plate
from app.solver import solve

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def create_app():
    """创建 Flask 应用实例"""
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates"),
        static_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), "static"),
    )
    app.config.from_object(Config)

    # 确保上传目录存在
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

    @app.route("/")
    def index():
        """首页"""
        return render_template("index.html")

    @app.route("/api/recognize", methods=["POST"])
    def api_recognize():
        """上传车牌照片识别"""
        file = request.files.get("file")

        # 校验文件
        valid, error = validate_file(file)
        if not valid:
            return _json_response(False, None, error)

        try:
            image_data = file.read()
            plate_number = recognize_plate(image_data)

            if plate_number is None:
                return _json_response(False, None, "无法识别车牌，请重新上传或手动输入车牌号")

            digits = extract_digits(plate_number)
            if not digits:
                return _json_response(False, None, "车牌号中未包含数字，无法进行运算")

            logger.info(f"车牌识别成功: {plate_number}, 数字: {digits}")
            return _json_response(
                True,
                {"plate_number": plate_number, "digits": digits},
                "识别成功",
            )
        except Exception as e:
            logger.error(f"车牌识别处理异常: {e}")
            return _json_response(False, None, "车牌识别处理失败，请重试")

    @app.route("/api/extract", methods=["POST"])
    def api_extract():
        """提取车牌数字"""
        data = request.get_json(silent=True) or {}
        plate_number = data.get("plate_number", "")

        if not plate_number:
            return _json_response(False, None, "请输入车牌号")

        digits = extract_digits(plate_number)
        if not digits:
            return _json_response(False, None, "车牌号中未包含数字，无法进行运算")

        logger.info(f"数字提取成功: {plate_number} -> {digits}")
        return _json_response(True, {"digits": digits}, "提取成功")

    @app.route("/api/solve", methods=["POST"])
    def api_solve():
        """运算求解"""
        data = request.get_json(silent=True) or {}
        digits = data.get("digits", "")
        target = data.get("target")

        # 校验数字
        valid, error = validate_digits(digits)
        if not valid:
            return _json_response(False, None, error)

        # 校验目标数字
        valid, error = validate_target(target)
        if not valid:
            return _json_response(False, None, error)

        target_int = int(target)

        # 求解
        expression, result = solve(digits, target_int)

        if expression is not None:
            logger.info(f"求解成功: {expression} = {result}")
            return _json_response(
                True,
                {"expression": expression, "result": result},
                "求解成功",
            )
        else:
            logger.info(f"无法实现: digits={digits}, target={target_int}")
            return _json_response(
                True,
                {"expression": None, "result": None},
                "无法实现",
            )

    return app


def _json_response(success, data, message):
    """统一 JSON 响应格式

    Args:
        success: 是否成功
        data: 响应数据
        message: 响应消息

    Returns:
        Flask JSON 响应
    """
    return jsonify({"success": success, "data": data, "message": message})


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
