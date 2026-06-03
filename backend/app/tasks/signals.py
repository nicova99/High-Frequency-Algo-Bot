from app.tasks.market_data import celery_app


@celery_app.task(name="calculate_signals")
def calculate_signals():
    return {"status": "completed", "signals": 0}


@celery_app.task(name="process_signal")
def process_signal(signal_id: str):
    return {"status": "processed", "signal_id": signal_id}
