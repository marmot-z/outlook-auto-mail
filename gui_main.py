import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry # type: ignore
import threading
import schedule
import time
import datetime
import math
from typing import Sequence, Union
from email_send import send_email
import scheduler_task
from blinker import signal
import os
import settings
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
        ttk.Label(frm, text="邮件标题").grid(row=1, column=0, sticky="w", pady=6)
        self.subject_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.subject_var).grid(row=1, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="附件").grid(row=2, column=0, sticky="w", pady=6)
        self.attachment_var = tk.StringVar()
        att_entry = ttk.Entry(frm, textvariable=self.attachment_var)
        att_entry.grid(row=2, column=1, sticky="ew", pady=6)
        att_entry.bind("<Button-1>", self._on_attachment_click)
        ttk.Label(frm, text="邮件正文").grid(row=3, column=0, sticky="nw", pady=6)
        self.body_txt = tk.Text(frm, height=8)
        self.body_txt.grid(row=3, column=1, sticky="nsew", pady=6)
        ttk.Label(frm, text="重复次数").grid(row=4, column=0, sticky="w", pady=6)
        self.count_var = tk.StringVar(value="1")
        ttk.Spinbox(frm, from_=1, to=1000, textvariable=self.count_var, width=8).grid(row=4, column=1, sticky="w", pady=6)
        ttk.Label(frm, text="发送间隔(毫秒)").grid(row=5, column=0, sticky="w", pady=6)
        self.interval_var = tk.StringVar(value="10")
        ttk.Spinbox(frm, from_=1, to=10080, textvariable=self.interval_var, width=8).grid(row=5, column=1, sticky="w", pady=6)
        ttk.Label(frm, text="发送时间").grid(row=6, column=0, sticky="w", pady=6)
        self.send_time_var = tk.StringVar(value="08:30")
        dt_frm = ttk.Frame(frm)
        dt_frm.grid(row=6, column=1, sticky="w", pady=6)
        self.send_date = DateEntry(dt_frm, date_pattern="yyyy-mm-dd")
        self.send_date.grid(row=0, column=0, padx=(0, 6))
        self.hour_var = tk.StringVar(value="08")
        self.minute_var = tk.StringVar(value="30")
        self.second_var = tk.StringVar(value="00")
        ttk.Spinbox(dt_frm, from_=0, to=23, textvariable=self.hour_var, width=3).grid(row=0, column=1, sticky="w")
        ttk.Label(dt_frm, text=":").grid(row=0, column=2, padx=(2,2))
        ttk.Spinbox(dt_frm, from_=0, to=59, textvariable=self.minute_var, width=3).grid(row=0, column=3, sticky="w")
        ttk.Label(dt_frm, text=":").grid(row=0, column=4, padx=(2,2))
        ttk.Spinbox(dt_frm, from_=0, to=59, textvariable=self.second_var, width=3).grid(row=0, column=5, sticky="w")
        self.countdown_label = tk.Label(frm, text="距离下次执行还剩 xx 小时 xx 分", fg="gray")
        self.countdown_label.grid(row=7, column=0, columnspan=2, sticky="w", pady=4)
        self.status_label = tk.Label(frm, text="", fg="gray")
        self.status_label.grid(row=8, column=0, columnspan=2, sticky="w", pady=2)
        btns = ttk.Frame(frm)
        btns.grid(row=9, column=1, sticky="e")
        ttk.Button(btns, text="保存", command=self.save).grid(row=0, column=0, padx=4)
        frm.columnconfigure(1, weight=1)
        frm.rowconfigure(3, weight=1)
        self._stop_event = threading.Event()
        self._worker = None
        self._executed = 0        
        self._update_countdown()
        scheduler_task.start_auto_with_providers()
        signal("sending").connect(self._on_sending_event, weak=False)

    def _on_attachment_click(self, event):
        path = filedialog.askopenfilename()
        if path:
            self.attachment_var.set(path)
        return "break"

    def _on_sending_event(self, sender, progress_count, progress_total, finished):
        def update():        
            self.status_label.config(text=f"{'发送完成' if finished else '正在发送'}，发送进度为：{progress_count}/{progress_total}")
            self.status_label.grid()
        self.root.after(0, update)

    def getSettingSendTime(self) -> str: 
        d = self.send_date.get_date()
        h = int(self.hour_var.get() or "0")
        m = int(self.minute_var.get() or "0")
        s = int(self.second_var.get() or "0")
        return datetime.datetime(d.year, d.month, d.day, h, m, s).strftime("%Y-%m-%d %H:%M:%S")

    def save(self):
        subject = self.subject_var.get().strip()
        body = self.body_txt.get("1.0", "end").strip()
        to_raw = self.to_var.get().strip()
        count = self.count_var.get().strip()
        interval = self.interval_var.get().strip()
        attachment_path = self.attachment_var.get().strip()
        send_datetime_str = self.getSettingSendTime()
        send_datetime = datetime.datetime.strptime(send_datetime_str, "%Y-%m-%d %H:%M:%S")

        if send_datetime <= datetime.datetime.now():
            messagebox.showerror("错误", "发送时间不能早于当前时间")
            return        

        settings.set_runtime({
            "subject": subject,
            "body": body,
            "toEmail": to_raw,
            "loop": count,
            "interval": interval,
            "sendDateTime": send_datetime_str,
            "attachmentPath": attachment_path,
        })

        scheduler_task.start_auto_with_providers()
        self.status_label.grid_remove()
        messagebox.showinfo("提示", "配置已保存")

    def _update_countdown(self):
        target = datetime.datetime.strptime(self.getSettingSendTime(), "%Y-%m-%d %H:%M:%S")
        now = datetime.datetime.now()
        delta = (target - now).total_seconds()

        if delta <= 0:
             self.countdown_label.config(text="执行时间已过期")
        else:
            minutes = 0 if delta <= 0 else math.ceil(delta / 60)
            days = minutes // (60 * 24)
            rem_minutes = minutes - days * 24 * 60
            hours = rem_minutes // 60
            mins = rem_minutes % 60
            self.countdown_label.config(text=f"{days} 天 {hours} 小时 {mins} 分后开始执行发送")
        self.root.after(10 * 1000, self._update_countdown)

def main():
    root = tk.Tk()
    App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
