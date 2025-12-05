from typing import Sequence, Union
import platform
from pathlib import Path


def send_email(
    subject: str,
    body: str,
    to: Union[str, Sequence[str]],
    attachment_path: Union[str, None] = None,
) -> None:
    """使用 Outlook 发送邮件（依赖 pywin32）。

    参数由外部传入：
    - subject: 邮件标题
    - body: 邮件正文（纯文本）
    - to: 目标邮箱，字符串或字符串序列
    """
    if platform.system() != "Windows":
        raise RuntimeError("需要在 Windows 上运行并安装 Outlook 与 pywin32")

    try:
        import win32com.client as win32  # type: ignore
    except Exception as e:
        raise RuntimeError("未检测到 pywin32，请先安装：pip install pywin32") from e

    app = win32.Dispatch("Outlook.Application")
    mail = app.CreateItem(0)  # olMailItem

    recipients = to if isinstance(to, str) else ";".join(to)
    mail.Subject, mail.Body, mail.To = subject, body, recipients
    if attachment_path:
        p = Path(attachment_path)
        if not p.is_file():
            raise FileNotFoundError(f"附件不存在或不是文件：{attachment_path}")
        try:
            mail.Attachments.Add(str(p))
        except Exception as e:
            raise RuntimeError(f"添加附件失败：{attachment_path}") from e
    mail.Send()
