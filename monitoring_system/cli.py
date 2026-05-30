from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from monitoring_system.connectors.csv_connector import CsvConnector
from monitoring_system.contracts.loader import load_contract
from monitoring_system.core.orchestrator import MonitoringOrchestrator
from monitoring_system.observability.alerts import ConsoleAlertSink
from monitoring_system.registry.metadata_registry import LocalMetadataRegistry


def main() -> None:
    parser = argparse.ArgumentParser(description="Intelligent monitoring system CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    run_once = sub.add_parser("run-once")
    run_once.add_argument("--contract", required=True)
    run_once.add_argument("--data", required=True)
    run_once.add_argument("--baseline")
    run_once.add_argument("--registry", default=".monitoring_registry")
    args = parser.parse_args()

    if args.command == "run-once":
        contract = load_contract(args.contract)
        orchestrator = MonitoringOrchestrator(
            connector=CsvConnector(),
            registry=LocalMetadataRegistry(args.registry),
            alert_sink=ConsoleAlertSink(),
        )
        run = orchestrator.run_once(contract, args.data, args.baseline)
        print(json.dumps(asdict(run), indent=2))


if __name__ == "__main__":
    main()

