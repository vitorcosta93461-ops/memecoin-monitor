"""Ponto de entrada do monitor de memecoins.

Uso:
    python main.py           # roda 24/7
    python main.py --once    # roda um único ciclo (útil para testar)
"""

import argparse
import logging
import sys

from memecoin_monitor.config import load_config
from memecoin_monitor.monitor import Monitor


def main() -> int:
    parser = argparse.ArgumentParser(description="Monitor de memecoins 24/7")
    parser.add_argument("--once", action="store_true", help="executa apenas um ciclo e sai")
    parser.add_argument("--verbose", action="store_true", help="logs de depuração")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    monitor = Monitor(load_config())
    if args.once:
        monitor.run_once()
    else:
        monitor.run_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
