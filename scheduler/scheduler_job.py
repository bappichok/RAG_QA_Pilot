import time
import logging
import schedule

from backend.lib.settings import get_settings
from backend.ingest.ingest_all import run_all

# Configure basic logging for the scheduler
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

def job():
    """Job to run the full ingestion pipeline."""
    log.info("Starting scheduled ingestion job...")
    try:
        results = run_all()
        log.info(f"Ingestion job completed successfully. Results: {results}")
    except Exception as e:
        log.error(f"Error during scheduled ingestion: {e}", exc_info=True)

def main():
    cfg = get_settings()
    interval_hours = cfg.ingest_interval_hours
    
    if interval_hours <= 0:
        log.error("INGEST_INTERVAL_HOURS must be > 0. Scheduler exiting.")
        return

    log.info(f"Configuring scheduler to run ingestion every {interval_hours} hour(s).")
    
    # Schedule the job
    schedule.every(interval_hours).hours.do(job)

    # Initial run is optional, but usually good to do on startup
    # log.info("Running initial ingestion before starting the schedule loop...")
    # job()

    log.info("Scheduler started. Waiting for the next execution window...")
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    main()
