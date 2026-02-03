from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        run_daily_scraper,
        trigger=CronTrigger(hour=2, minute=0),
        id='daily_sap_scraper',
        name='Scrape SAP events daily at 2 AM',
        replace_existing=True
    )
    scheduler.start()
    logger.info("Scheduler started for daily SAP event scraping")
    return scheduler

def run_daily_scraper():
    from scraper import run_scraper
    logger.info(f"Running scheduled scraper at {datetime.utcnow()}")
    try:
        run_scraper()
    except Exception as e:
        logger.error(f"Scheduled scraper failed: {e}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run_daily_scraper()
    else:
        scheduler = start_scheduler()
        try:
            import time
            while True:
                time.sleep(1)
        except (KeyboardInterrupt, SystemExit):
            scheduler.shutdown()