import schedule
import time
import datetime
import threading
import random
from typing import Sequence, Union
import os
import settings_io
from email_send import send_email
import sys

_sending_status = False
_progress_count = 0
_progress_total = 0

def _split_recipients(s: str) -> Sequence[str]:
    return [p.strip() for p in s.replace(";", ",").split(",") if p.strip()]

def _run_interval(subject: str, body: str, to_param: Union[str, Sequence[str]], repeat: int, interval_secs: int = 10):
    global _sending_status
    global _progress_count, _progress_total
    _sending_status = True
    print("开始发送邮件")
    try:
        count = 0
        _progress_count = 0
        _progress_total = repeat
        while True:
            send_email(subject, body, to_param)
            count += 1
            _progress_count = count
            if repeat > 0 and count >= repeat:
                break
            time.sleep(interval_secs + random.randint(0, 10))
    finally:
        _sending_status = False

def start_auto_with_providers():
    sched = schedule.Scheduler()
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(__file__)
    path = os.path.join(base, "settings.properties")
    data = settings_io.load_settings(path)
    subject = (data.get("subject", "").strip())
    body = (data.get("body", "").strip())
    to_raw = (data.get("toEmail", "").strip())
    raw = (data.get("sendTime")).strip()
    hh_s, mm_s = [p.strip() for p in raw.split(":", 1)]
    hh, mm = int(hh_s), int(mm_s)
    send_time = f"{hh:02d}:{mm:02d}"

    print(f"send_time: {send_time}")

    def job():    
        if not subject or not body or not to_raw:
            return
        recipients = _split_recipients(to_raw)
        to_param: Union[str, Sequence[str]] = recipients[0] if len(recipients) == 1 else recipients
        repeat = int((data.get("loop", "0") or "0"))
        interval_secs = int((data.get("interval", "10") or "10"))
        threading.Thread(target=_run_interval, args=(subject, body, to_param, repeat, interval_secs), daemon=True).start()
    sched.every().day.at(send_time).do(job)
    def loop():
        while True:
            sched.run_pending()
            time.sleep(1)
    threading.Thread(target=loop, daemon=True).start()

def is_sending() -> bool:
    return _sending_status

def get_progress() -> tuple[int, int]:
    return _progress_count, _progress_total
