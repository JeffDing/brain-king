import itertools
import time
import logging

from app.config import Config

logger = logging.getLogger(__name__)

OPERATORS = ["+", "-", "×", "÷"]


def solve(digits, target):
    """对车牌数字进行全排列与运算符组合的穷举求解

    Args:
        digits: 数字字符串，如 "1234"
        target: 目标整数

    Returns:
        tuple[str|None, int|None]: (表达式字符串, 结果) 或 (None, None) 表示无法实现
    """
    if not digits:
        return None, None

    numbers = [int(d) for d in digits]
    n = len(numbers)

    if n == 1:
        if numbers[0] == target:
            return str(numbers[0]), target
        return None, None

    start_time = time.time()
    timeout = Config.SOLVER_TIMEOUT

    # 遍历数字的全排列
    seen_permutations = set()
    for perm in itertools.permutations(numbers):
        # 去重：跳过相同的排列
        if perm in seen_permutations:
            continue
        seen_permutations.add(perm)

        # 检查超时
        if time.time() - start_time > timeout:
            logger.warning("运算求解超时")
            return None, None

        # 遍历运算符组合
        for ops in itertools.product(OPERATORS, repeat=n - 1):
            result = _evaluate(list(perm), list(ops))
            if result is not None and result == target:
                expression = _build_expression(list(perm), list(ops))
                logger.info(f"求解成功: {expression} = {target}")
                return expression, target

    logger.info(f"无法实现: digits={digits}, target={target}")
    return None, None


def _evaluate(numbers, operators):
    """从左到右依次计算表达式

    Args:
        numbers: 数字列表
        operators: 运算符列表

    Returns:
        int|None: 计算结果，除法约束不满足时返回 None
    """
    result = numbers[0]
    for i, op in enumerate(operators):
        next_num = numbers[i + 1]
        if op == "+":
            result = result + next_num
        elif op == "-":
            result = result - next_num
        elif op == "×":
            result = result * next_num
        elif op == "÷":
            if next_num == 0:
                return None
            if result % next_num != 0:
                return None
            result = result // next_num
        else:
            return None
    return result


def _build_expression(numbers, operators):
    """将数字和运算符拼接为表达式字符串

    Args:
        numbers: 数字列表
        operators: 运算符列表

    Returns:
        str: 表达式字符串，如 "1+2+3+4"
    """
    parts = [str(numbers[0])]
    for i, op in enumerate(operators):
        parts.append(op)
        parts.append(str(numbers[i + 1]))
    return "".join(parts)
