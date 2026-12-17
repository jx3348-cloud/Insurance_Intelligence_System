from pathlib import Path
from datetime import datetime
import argparse
import json
import time
import logging

from document_processor import (
    RAW_DIR, scan_documents, calculate_hash, process_documents
)
from nlp_trainer import retrain_nlp_models
from nlp_service import update_nlp_topics
from document_service import sync_health_documents

BASE_DIR = Path(__file__).resolve().parent
ANALYTICS_DIR = BASE_DIR / 'data_lake' / 'analytics'
ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
STATE_FILE = ANALYTICS_DIR / 'pipeline_state.json'
LOG_FILE = ANALYTICS_DIR / 'pipeline.log'
CHECK_INTERVAL = 10
PIPELINE_VERSION = 2

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[logging.FileHandler(LOG_FILE, encoding='utf-8'),
              logging.StreamHandler()]
)


def get_current_state():
    return {f.relative_to(RAW_DIR).as_posix(): calculate_hash(f)
            for f in scan_documents()}


def load_previous_state():
    if not STATE_FILE.exists():
        return {}
    return json.loads(STATE_FILE.read_text(encoding='utf-8'))


def save_state(files):
    data = {'pipeline_version': PIPELINE_VERSION,
            'last_successful_run': datetime.now().astimezone().isoformat(),
            'files': files}
    temp = STATE_FILE.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=4), encoding='utf-8')
    temp.replace(STATE_FILE)


def run_pipeline(force=False):
    current = get_current_state()
    state = load_previous_state()
    previous = state.get('files', {})
    if not current:
        logging.warning('No source documents. Last successful results retained.')
        return False
    if (not force and current == previous and
            state.get('pipeline_version') == PIPELINE_VERSION):
        logging.info('No data changes. Retraining skipped.')
        return False
    logging.info('Data changes detected or pipeline upgrade requested.')
    logging.info('Added files: %s', sorted(current.keys() - previous.keys()))
    logging.info('Deleted files: %s', sorted(previous.keys() - current.keys()))
    logging.info('Modified files: %s', sorted(k for k in current.keys() & previous.keys() if current[k] != previous[k]))
    start = time.perf_counter()
    try:
        logging.info('Step 1: Processing documents')
        documents = process_documents()
        if documents.empty:
            raise ValueError('No processed documents')
        logging.info('Step 2: Retraining NLP models')
        topics = retrain_nlp_models()
        if len(topics) != 5:
            raise ValueError('Unexpected topic count')
        if get_current_state() != current:
            raise RuntimeError('Source changed during processing; retry required')
        logging.info('Step 3: Updating PostgreSQL research topics')
        updated = update_nlp_topics()
        logging.info('Topics updated: %s', updated)
        logging.info('Step 4: Synchronizing health document metadata')
        result = sync_health_documents()
        logging.info('Documents inserted: %s', result['inserted'])
        logging.info('Documents updated: %s', result['updated'])
        if get_current_state() != current:
            raise RuntimeError('Source changed during synchronization; retry required')
        save_state(current)
        logging.info('Execution time: %.2f seconds', time.perf_counter() - start)
        logging.info('Pipeline completed successfully!')
        return True
    except Exception:
        logging.exception('Pipeline execution failed. Successful state not advanced.')
        return False


def monitor_pipeline():
    logging.info('Automated pipeline monitor started.')
    logging.info('Checking every %s seconds. Press Ctrl+C to stop.', CHECK_INTERVAL)
    try:
        while True:
            try:
                run_pipeline()
            except Exception:
                logging.exception('Monitoring error.')
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        logging.info('Pipeline monitor stopped.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--once', action='store_true', help='Force one processing run and exit')
    args = parser.parse_args()
    if args.once:
        raise SystemExit(0 if run_pipeline(force=True) else 1)
    monitor_pipeline()
