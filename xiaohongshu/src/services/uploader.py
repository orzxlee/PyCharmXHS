import os
import paramiko
import logging
from typing import Optional, BinaryIO


class SFTPUploaderService:
    def __init__(self,
                 host: str,
                 username: str,
                 password: Optional[str] = None,
                 private_key_path: Optional[str] = None,
                 port: int = 22):
        """初始化 SFTP 客户端"""
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.private_key_path = private_key_path
        self.ssh = None
        self.sftp = None
        self.logger = logging.getLogger(self.__class__.__name__)

        # 配置日志
        logging.basicConfig(
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            level=logging.INFO
        )

    def connect(self) -> bool:
        """连接到 SFTP 服务器"""
        try:
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            if self.private_key_path:
                private_key = paramiko.RSAKey.from_private_key_file(self.private_key_path)
                self.ssh.connect(
                    hostname=self.host,
                    port=self.port,
                    username=self.username,
                    pkey=private_key
                )
            else:
                self.ssh.connect(
                    hostname=self.host,
                    port=self.port,
                    username=self.username,
                    password=self.password
                )

            self.sftp = self.ssh.open_sftp()
            self.logger.info(f"✅ 成功连接到 {self.username}@{self.host}:{self.port}")
            return True
        except Exception as e:
            self.logger.error(f"❌ 连接失败: {str(e)}")
            return False

    def disconnect(self):
        """断开连接"""
        if self.sftp:
            self.sftp.close()
        if self.ssh:
            self.ssh.close()
        self.logger.info("🔌 连接已关闭")

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()

    def create_directory_recursively(self, path: str) -> bool:
        """
        递归创建远程目录
        :param path: 要创建的目录路径
        :return: 创建成功返回 True，否则 False
        """
        # 标准化路径 - 确保以/开头且没有结尾斜杠
        normalized_path = path.rstrip('/')
        if not normalized_path.startswith('/'):
            normalized_path = '/' + normalized_path

        # 分割路径为各个部分
        parts = normalized_path.split('/')
        current_path = ''

        try:
            # 从根目录开始创建
            for part in parts:
                if not part:  # 跳过空部分（如开头的空字符串）
                    continue

                current_path += '/' + part

                try:
                    # 检查目录是否存在
                    self.sftp.stat(current_path)
                    self.sftp.chdir(current_path)
                    self.logger.info(f"📁 目录已存在: {current_path}")
                except FileNotFoundError:
                    # 目录不存在，创建它
                    try:
                        self.sftp.mkdir(current_path)
                        self.logger.info(f"📁 创建目录: {current_path}")
                    except Exception as e:
                        self.logger.error(f"❌ 创建目录失败 {current_path}: {str(e)}")
                        return False
            return True
        except Exception as e:
            self.logger.error(f"❌ 递归创建目录失败: {str(e)}")
            return False

    def upload_stream(self,
                      base_path: str,
                      directory: str,
                      sftp_filename: str,
                      input_stream: BinaryIO,
                      permission: int = 0o755) -> bool:
        """
        将输入流的数据上传到sftp作为文件

        :param base_path: 服务器的基础路径
        :param directory: 上传到该目录
        :param sftp_filename: sftp端文件名
        :param input_stream: 输入流（文件类对象）
        :param permission: 文件权限（八进制），默认755
        :return: 上传成功返回 True，否则 False
        """
        # 构建完整目录路径
        full_directory = f"{base_path.rstrip('/')}/{directory.lstrip('/')}".rstrip('/')

        try:
            # 1. 尝试切换到目标目录
            try:
                self.sftp.chdir(full_directory)
                self.logger.info(f"📂 进入目录: {full_directory}")
            except FileNotFoundError:
                # 目录不存在，递归创建
                if not self.create_directory_recursively(full_directory):
                    raise RuntimeError(f"无法创建目录: {full_directory}")

                # 再次尝试进入目录
                self.sftp.chdir(full_directory)
                self.logger.info(f"📂 进入新创建的目录: {full_directory}")

            # 2. 上传文件
            self.sftp.putfo(input_stream, sftp_filename)
            self.logger.info(f"📤 上传文件: {sftp_filename}")

            # 3. 设置文件权限
            self.sftp.chmod(sftp_filename, permission)
            self.logger.info(f"🔒 设置权限 {oct(permission)} 文件: {sftp_filename}")

            return True

        except Exception as e:
            self.logger.error(f"❌ 上传失败! base_path={base_path}, directory={directory}, filename={sftp_filename}")
            self.logger.exception(e)
            return False

    def upload_directory(self,
                         local_dir: str,
                         base_path: str,
                         remote_dir: str,
                         permission: int = 0o755) -> bool:
        """
        上传整个目录到SFTP服务器

        :param local_dir: 本地目录路径
        :param base_path: SFTP服务器基础路径
        :param remote_dir: 远程目录路径（相对于base_path）
        :param permission: 文件权限，默认755
        :return: 上传成功返回 True，否则 False
        """

        # 获取当前工作目录
        current_working_dir = os.getcwd()
        # 构建完整的本地绝对路径
        full_local_dir = os.path.join(current_working_dir, local_dir)

        # 规范化路径（解决路径分隔符和相对路径问题）
        full_local_dir = os.path.normpath(full_local_dir)

        if not os.path.isdir(full_local_dir):
            self.logger.error(f"❌ 本地目录不存在: {full_local_dir}")
            return False

        try:
            # 确保本地目录存在
            if not os.path.exists(full_local_dir):
                raise FileNotFoundError(f"本地目录不存在: {full_local_dir}")

            # 获取目录下所有文件
            files = [f for f in os.listdir(full_local_dir) if os.path.isfile(os.path.join(full_local_dir, f))]
            total_files = len(files)
            uploaded_count = 0

            if total_files == 0:
                self.logger.warning(f"⚠️ 目录中没有文件: {full_local_dir}")
                return True

            self.logger.info(f"📂 开始上传目录: {full_local_dir} → {base_path}/{remote_dir}")
            self.logger.info(f"📄 共发现 {total_files} 个文件需要上传")

            # 上传每个文件
            for filename in files:
                local_path = os.path.join(full_local_dir, filename)
                try:
                    with open(local_path, 'rb') as file_stream:
                        if self.upload_stream(base_path, remote_dir, filename, file_stream, permission):
                            uploaded_count += 1
                            self.logger.info(f"✅ ({uploaded_count}/{total_files}) 文件上传成功: {filename}")
                        else:
                            self.logger.error(f"❌ ({uploaded_count + 1}/{total_files}) 文件上传失败: {filename}")
                except Exception as e:
                    self.logger.error(f"❌ 打开/上传文件失败 {filename}: {str(e)}")

            success_rate = (uploaded_count / total_files) * 100
            self.logger.info(f"🎉 上传完成! 成功: {uploaded_count}/{total_files} ({success_rate:.1f}%)")
            return uploaded_count == total_files

        except Exception as e:
            self.logger.error(f"❌ 上传目录失败: {str(e)}")
            return False

    def upload_red_data(
            self,
            billing_period: str,
            red_id: str,
            local_base_dir: str = ".",
            sftp_base_path: str = "/data/dpi/xhs_bozhu"
    ) -> bool:
        """
        上传指定账期和red_id下的json和video数据到SFTP服务器

        :param billing_period: 账期（如20251112）
        :param red_id: 小红书ID（如xiaoye7610）
        :param local_base_dir: 本地基础目录，默认为当前目录
        :param sftp_base_path: SFTP基础路径，默认为/root/crawlerData
        :return: 所有存在的目录上传成功返回True，否则返回False
        """
        # 构建本地目录路径
        local_red_dir = os.path.join(local_base_dir, billing_period, red_id)
        local_json_dir = os.path.join(local_red_dir, "json_data")
        local_video_dir = os.path.join(local_red_dir, "video_data")

        # 构建远程目录路径
        remote_red_dir = f"{billing_period}/{red_id}"
        remote_json_dir = f"{remote_red_dir}/json_data"
        remote_video_dir = f"{remote_red_dir}/video_data"

        all_success = True

        try:
            # 上传json_data目录（如果存在）
            if os.path.exists(local_json_dir) and os.path.isdir(local_json_dir):
                self.logger.info(f"📤 开始上传JSON数据: {local_json_dir}")
                json_success = self.upload_directory(
                    local_dir=local_json_dir,
                    base_path=sftp_base_path,
                    remote_dir=remote_json_dir
                )
                all_success = all_success and json_success
            else:
                self.logger.info(f"📁 JSON数据目录不存在，跳过上传: {local_json_dir}")

            # 上传video_data目录（如果存在）
            if os.path.exists(local_video_dir) and os.path.isdir(local_video_dir):
                self.logger.info(f"📤 开始上传视频数据: {local_video_dir}")
                video_success = self.upload_directory(
                    local_dir=local_video_dir,
                    base_path=sftp_base_path,
                    remote_dir=remote_video_dir
                )
                all_success = all_success and video_success
            else:
                self.logger.info(f"📁 视频数据目录不存在，跳过上传: {local_video_dir}")

        except Exception as e:
            self.logger.error(f"❌ 上传过程发生错误: {str(e)}", exc_info=True)
            return False

        return all_success

# 使用示例
if __name__ == "__main__":
    # # 配置连接信息
    # HOST = "172.21.18.43"
    # USER = "root"
    # PASSWORD = "CCtt51!0"  # 或使用私钥
    # PORT = 22
    #
    # # 本地目录路径
    # #LOCAL_DIR = r"C:\Users\orzxlee\PyCharmMiscProject\xiaohongshu\json_data\939067172"
    # LOCAL_DIR = r"\json_data\6925190162"
    # red_id = LOCAL_DIR.split("\\")[-1]
    # # 远程目录配置
    # BASE_PATH = "/root/crawlerData"
    # REMOTE_DIR = "xhsTest/json_data/" + red_id + "/"
    #
    # try:
    #     # 创建上传器并上传整个目录
    #     with SFTPUploaderService(
    #             host=HOST,
    #             username=USER,
    #             password=PASSWORD,
    #             port=PORT
    #     ) as uploader:
    #         # 上传整个目录
    #         success = uploader.upload_directory(
    #             local_dir=LOCAL_DIR,
    #             base_path=BASE_PATH,
    #             remote_dir=REMOTE_DIR,
    #             permission=0o755  # 设置文件权限
    #         )
    #
    #         if success:
    #             print("✅ 所有文件上传成功!")
    #         else:
    #             print("⚠️ 部分文件上传失败，请检查日志")
    #
    # except Exception as e:
    #     print(f"❌ 发生错误: {str(e)}")
    # finally:
    #     print("程序执行完毕")

    # SFTP服务器配置
    # # 配置日志
    # logging.basicConfig(
    #     level=logging.INFO,
    #     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    # )

    # SFTP服务器配置
    SFTP_HOST = "172.21.18.43"
    SFTP_USER = "root"
    SFTP_PASSWORD = "CCtt51!0"  # 或使用私钥
    SFTP_PORT = 22

    # 要上传的数据配置
    BILLING_PERIOD = "20251112"  # 账期
    RED_ID = "xiaoye7610"  # 小红书ID
    LOCAL_BASE_DIR = "."  # 本地基础目录

    try:
        with SFTPUploaderService(
                host=SFTP_HOST,
                username=SFTP_USER,
                password=SFTP_PASSWORD,
                port=SFTP_PORT
        ) as uploader:
            success = uploader.upload_red_data(
                billing_period=BILLING_PERIOD,
                red_id=RED_ID,
                local_base_dir=LOCAL_BASE_DIR
            )

            if success:
                uploader.logger.info("✅ 所有存在的数据目录均上传成功!")
            else:
                uploader.logger.warning("⚠️ 部分数据上传失败，请检查日志")
    except Exception as e:
        uploader.logger.error(f"❌ 执行上传失败: {str(e)}", exc_info=True)
