import os


class Config:
    """应用配置类"""

    # OCR 引擎选择：hyperlpr3 或 paddleocr
    OCR_ENGINE = os.environ.get("OCR_ENGINE", "hyperlpr3")

    # 文件上传限制
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

    # 运算求解超时时间（秒）
    SOLVER_TIMEOUT = 5

    # 目标数字取值范围
    TARGET_MIN = -99999
    TARGET_MAX = 99999

    # Flask 密钥
    SECRET_KEY = os.environ.get("SECRET_KEY", "brain-king-secret-key")

    # 上传文件夹
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
