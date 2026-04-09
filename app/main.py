from __future__ import annotations

import argparse
import logging
import time

from app.config import load_settings
from app.workflow import NdaWorkflow


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gmail NDA auto-review and auto-fill")
    parser.add_argument("--run-once", action="store_true", help="Run one polling cycle and exit")
    parser.add_argument(
        "--poll-seconds",
        type=int,
        default=None,
        help="Polling interval in seconds (overrides GMAIL_POLL_SECONDS)",
    )
    return parser.parse_args()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args()

    settings = load_settings()
    poll_seconds = args.poll_seconds or settings.gmail_poll_seconds

    workflow = NdaWorkflow(settings)

    if args.run_once:
        results = workflow.run_once()
        logging.info("Processed %d NDA candidate(s)", len(results))
        return

    while True:
        try:
            results = workflow.run_once()
            logging.info("Processed %d NDA candidate(s)", len(results))
        except Exception as exc:
            logging.exception("Workflow cycle failed: %s", exc)

        time.sleep(poll_seconds)


if __name__ == "__main__":
    main()
