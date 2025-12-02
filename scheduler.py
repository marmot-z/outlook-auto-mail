from typing import Sequence, Union
from apscheduler.schedulers.blocking import BlockingScheduler
from email_send import send_email


def schedule_monthly_first_monday(subject: str, body: str, to: Union[str, Sequence[str]]) -> None:
    scheduler = BlockingScheduler()
    scheduler.add_job(
        send_email,
        "cron",
        day="1-7",
        day_of_week="mon",
        args=[subject, body, to],
        id="monthly_first_monday_email",
        replace_existing=True,
    )
    scheduler.start()