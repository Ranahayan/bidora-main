import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('shoes')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    'close-ended-biddings': {
        'task': 'apps.bidding.tasks.close_ended_biddings',
        'schedule': 60.0,  # Every minute
    },
    'check-payment-deadlines': {
        'task': 'apps.bidding.tasks.check_payment_deadline',
        'schedule': 300.0,  # Every 5 minutes
    },
    'cleanup-expired-referrals': {
        'task': 'apps.referrals.tasks.cleanup_expired_codes',
        'schedule': crontab(hour=0, minute=0),  # Daily at midnight
    },
    'check-and-draw-expired-lotteries': {
        'task': 'apps.lottery.tasks.check_and_draw_expired_lotteries',
        'schedule': 60.0,  # Every minute
    },
}


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
