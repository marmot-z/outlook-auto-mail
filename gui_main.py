import tkinter as tk
from tkinter import ttk, messagebox
import threading
import schedule
import time
import datetime
import math
from typing import Sequence, Union
from email_send import send_email
import scheduler_task
import os
import settings_io
import sys

class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("auto email")
        frm = ttk.Frame(root, padding=10)
        frm.grid(sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        ttk.Label(frm, text="收件人邮箱 *").grid(row=0, column=0, sticky="w", pady=6)
        self.to_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.to_var).grid(row=0, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="邮件标题 *").grid(row=1, column=0, sticky="w", pady=6)
        self.subject_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.subject_var).grid(row=1, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="邮件正文 *").grid(row=2, column=0, sticky="nw", pady=6)
        self.body_txt = tk.Text(frm, height=8)
        self.body_txt.grid(row=2, column=1, sticky="nsew", pady=6)
        ttk.Label(frm, text="重复次数").grid(row=3, column=0, sticky="w", pady=6)
        self.count_var = tk.StringVar(value="100")
        ttk.Spinbox(frm, from_=1, to=1000, textvariable=self.count_var, width=8).grid(row=3, column=1, sticky="w", pady=6)
        ttk.Label(frm, text="发送间隔(秒)").grid(row=4, column=0, sticky="w", pady=6)
        self.interval_var = tk.StringVar(value="10")
        ttk.Spinbox(frm, from_=1, to=10080, textvariable=self.interval_var, width=8).grid(row=4, column=1, sticky="w", pady=6)
        ttk.Label(frm, text="发送时间(HH:MM)").grid(row=5, column=0, sticky="w", pady=6)
        self.send_time_var = tk.StringVar(value="08:30")
        ttk.Entry(frm, textvariable=self.send_time_var, width=10).grid(row=5, column=1, sticky="w", pady=6)
        self.countdown_label = tk.Label(frm, text="距离下次执行还剩 xx 小时 xx 分", fg="gray")
        self.countdown_label.grid(row=6, column=0, columnspan=2, sticky="w", pady=4)
        self.status_label = tk.Label(frm, text="", fg="gray")
        self.status_label.grid(row=7, column=0, columnspan=2, sticky="w", pady=2)
        btns = ttk.Frame(frm)
        btns.grid(row=8, column=1, sticky="e")
        ttk.Button(btns, text="保存", command=self.save).grid(row=0, column=0, padx=4)
        frm.columnconfigure(1, weight=1)
        frm.rowconfigure(2, weight=1)
        self._stop_event = threading.Event()
        self._worker = None
        self._executed = 0
        if getattr(sys, "frozen", False):
            base = os.path.dirname(sys.executable)
        else:
            base = os.path.dirname(__file__)
        self._settings_path = os.path.join(base, "settings.properties")
        data = settings_io.load_settings(self._settings_path)
        if "subject" in data:
            self.subject_var.set(data["subject"])
        if "body" in data:
            self.body_txt.delete("1.0", "end")
            self.body_txt.insert("end", data["body"])
        if "toEmail" in data:
            self.to_var.set(data["toEmail"])
        if "loop" in data:
            self.count_var.set(data["loop"])
        if "interval" in data:
            self.interval_var.set(data["interval"])
        if "sendTime" in data:
            self.send_time_var.set(data["sendTime"])
        self._update_countdown()
        self._update_status()
        scheduler_task.start_auto_with_providers()

    def save(self):
        subject = self.subject_var.get().strip()
        body = self.body_txt.get("1.0", "end").strip()
        to_raw = self.to_var.get().strip()
        count = self.count_var.get().strip()
        interval = self.interval_var.get().strip()
        settings_io.save_settings(self._settings_path, {
            "subject": subject,
            "body": body,
            "toEmail": to_raw,
            "loop": count,
            "interval": interval,
            "sendTime": self.send_time_var.get().strip(),
        })
        messagebox.showinfo("提示", "配置已保存")

    def _loop(self, count: int):
        while not self._stop_event.is_set() and self._executed < count:
            schedule.run_pending()
            time.sleep(1)
        schedule.clear()

    def _next_execute_time(self) -> datetime.datetime:
        now = datetime.datetime.now()
        raw = (self.send_time_var.get() or "08:30").strip()
        try:
            hh, mm = [int(x) for x in raw.split(":", 1)]
        except Exception:
            hh, mm = 8, 30
        return datetime.datetime(now.year, now.month, now.day, hh, mm)

    def _update_countdown(self):
        target = self._next_execute_time()
        now = datetime.datetime.now()
        delta = (target - now).total_seconds()
        minutes = 0 if delta <= 0 else math.ceil(delta / 60)
        hours = minutes // 60
        mins = minutes % 60
        self.countdown_label.config(text=f"{hours} 小时 {mins} 分后开始执行发送（超过 {self.send_time_var.get()} 后不执行）")
        self.root.after(60 * 1000, self._update_countdown)

    def _update_status(self):
        if scheduler_task.is_sending():
            done, total = scheduler_task.get_progress()
            self.status_label.config(text=f"正在发送，发送进度为：{done}/{total}")
            self.status_label.grid()
        else:
            self.status_label.config(text="")
            self.status_label.grid_remove()
        self.root.after(1000, self._update_status)

def main():
    root = tk.Tk()
    App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
