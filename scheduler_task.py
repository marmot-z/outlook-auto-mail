from apscheduler.schedulers.background import BackgroundScheduler
from blinker import signal
import time
import datetime
import threading
import random
from typing import Sequence, Union
import os
import settings
from email_send import send_email
import sys

_sending_status = False
_progress_count = 0
_progress_total = 0
_scheduler = None
_sending_signal = signal("sending")

def _split_recipients(s: str) -> Sequence[str]:
    return [p.strip() for p in s.replace(";", ",").split(",") if p.strip()]

def _run_interval(subject: str, body: str, to_param: Union[str, Sequence[str]], repeat: int, interval_ms: int = 10, attachment_path: Union[str, None] = None):
    global _progress_count, _progress_total
    _sending_status = True
    print("开始发送邮件")
    try:
        count = 0
        _progress_count = 0
        _progress_total = repeat
        _sending_signal.send("scheduler_task", progress_count=_progress_count, progress_total=_progress_total, finished=False)
        while True:
            send_email(subject, body, to_param, attachment_path=attachment_path)
            count += 1
            _progress_count = count
            _sending_signal.send("scheduler_task", progress_count=_progress_count, progress_total=_progress_total, finished=False)
            if repeat > 0 and count >= repeat:
                break
            time.sleep(max(0, interval_ms) / 1000.0)
    finally:
        _sending_status = False
        _sending_signal.send("scheduler_task", progress_count=_progress_count, progress_total=_progress_total, finished=True)

def start_auto_with_providers():
    rt = settings.get_runtime()
    data = rt if rt else {}
    subject = (data.get("subject", "").strip())
    body = (data.get("body", "").strip())
    to_raw = (data.get("toEmail", "").strip())
    sendDateTimeStr = (data.get("sendDateTime", "") or "").strip()

    if not sendDateTimeStr:
        return

    if not subject or not to_raw:
            return

    try:
        run_dt = datetime.datetime.strptime(sendDateTimeStr, "%Y-%m-%d %H:%M:%S")
    except Exception:
        return
    if run_dt <= datetime.datetime.now():
        return

    def job():    
        if not subject or not to_raw:
            return
        recipients = _split_recipients(to_raw)
        to_param: Union[str, Sequence[str]] = recipients[0] if len(recipients) == 1 else recipients
        repeat = int((data.get("loop", "0") or "0"))
        interval_ms = int((data.get("interval", "10") or "10"))
        attachment_path = data.get("attachmentPath") if isinstance(data, dict) else None
        threading.Thread(target=_run_interval, args=(subject, body, to_param, repeat, interval_ms, attachment_path), daemon=True).start()

    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler()
        _scheduler.start()
    _scheduler.add_job(job, "date", run_date=run_dt, id="one_time_send", replace_existing=True)
