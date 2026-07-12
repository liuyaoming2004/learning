import os
import time
import logging
import configparser
from logging.handlers import RotatingFileHandler


class Logger(object):
    """日志类
    配置文件读取 + 工程化时间分层日志 + 丰富日志格式
    输出方式：terminal / file / all
    """
    def __init__(self, logPath, logFileName, logMaxFileSize, logMaxFileNum,
                 logOutType, logLevel, log_logger=None):
        """
        Args:
            logPath：日志根目录
            logFileName：日志文件前缀名
            logMaxFileSize：单个日志文件最大大小(M)
            logMaxFileNum：最大保留日志文件个数
            logOutType：输出模式 terminal/file/all
            logLevel：日志等级 DEBUG/INFO/WARNING/ERROR/CRITICAL
            log_logger：外部可传入logger对象，不传则默认生成
        """
        # 配置参数接收
        self.log_path = logPath
        self.log_file_name = logFileName
        self.log_max_file_size_m = logMaxFileSize
        self.log_max_file_num = logMaxFileNum
        self.log_out_type = logOutType.lower()
        self.log_level = logLevel.upper()
        # ========== 【年月文件夹 + 按日日志文件】路径规则 ==========
        self.log_path_dir = os.path.join(self.log_path, time.strftime("%Y-%m"))
        self.log_file_full_path = os.path.join(
            self.log_path_dir,
            self.log_file_name + time.strftime("-%Y-%m-%d") + ".logs"
        )
        # 单位转换：配置是M，转为字节；原工程代码内部是KB计算，这里统一兼容
        self.max_byte = self.log_max_file_size_m * 1024 * 1024
        # 创建日志目录（支持多级目录，不会报错）
        os.makedirs(self.log_path, exist_ok=True)
        os.makedirs(self.log_path_dir, exist_ok=True)
        # 日志实例：支持外部传入，不传则默认
        self.__logger = log_logger or logging.getLogger("default_log_logger")
        self.__logger.setLevel(self._get_log_level())
        # 关键：清空handler，彻底解决重复打印BUG
        self.__logger.handlers.clear()

    def _get_log_level(self):
        """日志等级转换"""
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR,
            "CRITICAL": logging.CRITICAL
        }
        return level_map.get(self.log_level, logging.DEBUG)

    def getLogger(self):
        """初始化日志格式与输出渠道"""
        # 工程化完整日志格式：时间、毫秒、文件名、行号、等级、线程ID、函数名
        log_formatter = logging.Formatter(
            fmt='%(asctime)s,%(msecs)d %(filename)s[%(lineno)d] [%(levelname)s] %(message)s [tid:%(thread)s funName:%(funcName)s]',
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        def only_file():
            """仅输出文件"""
            file_handler = RotatingFileHandler(
                filename=self.log_file_full_path,
                mode='a',
                maxBytes=self.max_byte,
                backupCount=self.log_max_file_num,
                encoding='utf-8'
            )
            file_handler.setFormatter(log_formatter)
            self.__logger.addHandler(file_handler)
            return self.__logger

        def only_terminal():
            """仅输出控制台"""
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(log_formatter)
            self.__logger.addHandler(stream_handler)
            return self.__logger

        def file_and_terminal():
            """双输出"""
            only_file()
            only_terminal()
            return self.__logger

        choice_dict = {
            "terminal": only_terminal,
            "file": only_file,
            "all": file_and_terminal
        }
        return choice_dict.get(self.log_out_type, only_file)()


if __name__ == "__main__":

    cf = configparser.ConfigParser()
    cf.read("config.ini", encoding="utf-8")
    param = cf["LogParam"]

    logger = Logger(
        logPath=param["logPath"],
        logFileName=param["logFileName"],
        logMaxFileSize=int(param["logMaxFileSize"]),
        logMaxFileNum=int(param["logMaxFileNum"]),
        logOutType=param["logOutType"],
        logLevel=param["logLevel"]
    ).getLogger()

    logger.debug("debug")
    logger.info("info")
    logger.warning("warn")
    logger.error("error")
    logger.critical("critical")
