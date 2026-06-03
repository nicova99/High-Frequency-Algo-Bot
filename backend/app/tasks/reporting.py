from app.tasks.market_data import celery_app


@celery_app.task(name="generate_daily_report")
def generate_daily_report():
    return {"status": "completed", "report": {}}


@celery_app.task(name="take_portfolio_snapshot")
def take_portfolio_snapshot():
    return {"status": "completed"}
