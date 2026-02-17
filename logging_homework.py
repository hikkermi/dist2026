import json
import logging
import logging.config
import time
from functools import wraps
from pathlib import Path


def reset_logging():
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)
        try:
            h.close()
        except Exception:
            pass
    root.setLevel(logging.NOTSET)

    for name in ["app.security", "data_loader", __name__, "urllib3", "task4", "task7.decorator", "task2.calc"]:
        lg = logging.getLogger(name)
        lg.handlers.clear()
        lg.setLevel(logging.NOTSET)
        lg.propagate = True


def task1(n: int) -> int:
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s:%(name)s:%(message)s",
        force=True,
    )
    logger = logging.getLogger("task1")
    logger.debug("Старт вычисления, n=%s", n)
    if n < 0:
        logger.warning("Получено отрицательное n=%s; результат будет 0", n)
        return 0
    result = 0
    for i in range(n + 1):
        logger.debug("Шаг цикла i=%s, текущая сумма=%s", i, result)
        result += i
    logger.info("Сумма 1..n вычислена: %s", result)
    return result


# ВОПРОС (задание 1): что изменилось в читаемости и управляемости вывода?
# ОТВЕТ: когда вместо print() используются уровни (DEBUG/INFO/WARNING),
# вывод становится управляемым: можно одной настройкой (level) скрыть "шум"
# отладки, оставить только важное, а формат и направление вывода (консоль/файл)
# настраиваются централизованно, без правок по всему коду.

def calc_with_logging(x: float, y: float, op: str, logger: logging.Logger):
    logger.debug("Пользователь ввёл числа %s и %s, операцию %s", x, y, op)
    if op == "+":
        result = x + y
        logger.info("Результат операции: %s", result)
        return result
    if op == "-":
        result = x - y
        logger.info("Результат операции: %s", result)
        return result
    if op == "*":
        result = x * y
        logger.info("Результат операции: %s", result)
        return result
    if op == "/":
        if y == 0:
            logger.warning("Пользователь пытается делить на ноль")
            return None
        result = x / y
        logger.info("Результат операции: %s", result)
        return result
    logger.error("Введена недопустимая операция")
    return None

def task2():
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(levelname)s:%(name)s:%(message)s",
        force=True,
    )
    logger = logging.getLogger("task2.calc")
    x = float(input("Введите первое число: "))
    y = float(input("Введите второе число: "))
    op = input("Введите операцию (+, -, *, /): ").strip()
    calc_with_logging(x, y, op, logger)


# ВОПРОС (задание 2): как меняется вывод при уровне DEBUG, потом ERROR?
# ОТВЕТ: при DEBUG вы увидите ВСЁ (DEBUG/INFO/WARNING/ERROR), включая ввод и результат.
# При ERROR будут показаны только ошибки (ERROR/CRITICAL) — INFO/DEBUG/предупреждения пропадут.


def task3(base_dir: Path):
    reset_logging()
    warnings_path = base_dir / "warnings.log"
    security_path = base_dir / "security.log"
    root = logging.getLogger()
    root.setLevel(logging.WARNING)
    root_handler = logging.FileHandler(warnings_path, encoding="utf-8")
    root_handler.setLevel(logging.WARNING)
    root_handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
    root.addHandler(root_handler)
    sec = logging.getLogger("app.security")
    sec.setLevel(logging.INFO)
    sec.propagate = True
    sec_handler = logging.FileHandler(security_path, encoding="utf-8")
    sec_handler.setLevel(logging.INFO)
    sec_handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
    sec.addHandler(sec_handler)
    sec.warning("Внимание!")
    sec.info("Пользователь залогинился")
    return warnings_path, security_path


def task4(base_dir: Path):
    reset_logging()
    file_path = base_dir / "detailed.log"
    logger = logging.getLogger("task4")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG)
    console.setFormatter(logging.Formatter("[%(levelname)s] >> %(message)s"))
    file_h = logging.FileHandler(file_path, encoding="utf-8")
    file_h.setLevel(logging.DEBUG)
    file_h.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(name)s | %(levelname)s | %(message)s | file=%(filename)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(console)
    logger.addHandler(file_h)
    logger.error("Всё сломалось")
    logger.info("Но это сообщение тоже будет в файле")
    return file_path


def task5(base_dir: Path):
    app_debug_path = str(base_dir / "app_debug.log")
    LOG_CONFIG = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "pretty": {
                "format": "[%(levelname)s] %(name)s: %(message)s",
            }
        },
        "handlers": {
            "console_errors": {
                "class": "logging.StreamHandler",
                "level": "ERROR",
                "formatter": "pretty",
                "stream": "ext://sys.stdout",
            },
            "file_debug": {
                "class": "logging.FileHandler",
                "level": "DEBUG",
                "formatter": "pretty",
                "filename": app_debug_path,
                "encoding": "utf-8",
            },
        },
        "root": {
            "level": "DEBUG",
            "handlers": ["console_errors", "file_debug"],
        },
        "loggers": {
            "data_loader": {
                "level": "DEBUG",
                "handlers": ["file_debug"],
                "propagate": True,
            }
        },
    }
    logging.config.dictConfig(LOG_CONFIG)
    root = logging.getLogger()
    dl = logging.getLogger("data_loader")
    root.debug("root debug (в файл)")
    root.error("root error (в консоль и файл)")
    dl.info("data_loader info (в файл)")
    return LOG_CONFIG


# ВОПРОС (задание 5): Что удобнее — basicConfig или dictConfig для больших проектов?
# ОТВЕТ: dictConfig удобнее для больших проектов, потому что позволяет описать
# несколько логгеров/обработчиков/форматтеров централизованно и масштабируемо;
# basicConfig подходит для простых скриптов и быстрых демо.


def load_json_file(filename: str, logger: logging.Logger):
    try:
        data = Path(filename).read_text(encoding="utf-8")
    except FileNotFoundError:
        logger.error("Файл не найден")
        return None
    try:
        parsed = json.loads(data)
    except json.JSONDecodeError:
        logger.critical("Файл повреждён")
        logger.exception("Traceback")
        return None
    logger.info("JSON успешно загружен")
    return parsed


def task6(base_dir: Path):
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(levelname)s:%(name)s:%(message)s",
        force=True,
    )
    logger = logging.getLogger("task6")
    load_json_file(str(base_dir / "missing.json"), logger)
    bad = base_dir / "bad.json"
    bad.write_text("{not json}", encoding="utf-8")
    load_json_file(str(bad), logger)
    ok = base_dir / "ok.json"
    ok.write_text('{"a": 1}', encoding="utf-8")
    load_json_file(str(ok), logger)


def log_call(func):
    logger = logging.getLogger("task7.decorator")
    @wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(
            "Вызвана функция %s с аргументами: args=%s kwargs=%s",
            func.__name__,
            args,
            kwargs,
        )
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            logger.error("Ошибка в функции %s: %s", func.__name__, e, exc_info=True)
            raise
        finally:
            elapsed = time.perf_counter() - start
        logger.info("Функция %s завершилась за %.6fs", func.__name__, elapsed)
        return result
    return wrapper


@log_call
def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("n must be >= 0")
    res = 1
    for i in range(2, n + 1):
        res *= i
    return res


def task7():
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s:%(name)s:%(message)s",
        force=True,
    )
    factorial(5)
    try:
        factorial(-1)
    except ValueError:
        pass

def task8():
    reset_logging()
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s:%(name)s:%(message)s",
        force=True,
    )
    main_logger = logging.getLogger("my_app")
    main_logger.setLevel(logging.DEBUG)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    main_logger.debug("my_app DEBUG")
    logging.getLogger("urllib3").debug("urllib3 DEBUG")
    logging.getLogger("urllib3").warning("urllib3 WARNING")


def main():
    base_dir = Path.cwd()
    task1(5)
    task2()
    task3(base_dir)
    task4(base_dir)
    task5(base_dir)
    task6(base_dir)
    task7()
    task8()


if __name__ == "__main__":
    main()


