"""
CLI Tool for hyperparameter tuning framework
"""
import argparse
import json
import sys
import time
from typing import Dict, Any

import yaml
from tabulate import tabulate

from scheduler import Scheduler


# ----------------------------
# Utility
# ----------------------------
def load_config(config_file: str) -> Dict[str, Any]:
    """Load configuration from YAML or JSON file"""
    with open(config_file, 'r') as f:
        if config_file.endswith(('.yaml', '.yml')):
            return yaml.safe_load(f)
        return json.load(f)


# ----------------------------
# Create Experiment
# ----------------------------
def create_experiment(args):
    config = load_config(args.config)

    scheduler = Scheduler(
        rabbitmq_host=args.rabbitmq_host,
        postgres_host=args.postgres_host,
        postgres_db=args.postgres_db,
        postgres_user=args.postgres_user,
        postgres_password=args.postgres_password
    )

    try:
        scheduler.connect()

        experiment_id = scheduler.create_experiment(config)
        print(f"✓ Created experiment: {experiment_id}")

        print("Dispatching jobs to workers...")
        scheduler.dispatch_jobs(experiment_id, config)
        print("✓ All jobs dispatched")

        if args.monitor:
            print("\nMonitoring experiment progress (Ctrl+C to stop)...\n")
            monitor_experiment_loop(scheduler, experiment_id)
        else:
            print("\nTo monitor progress:")
            print(f"  python cli.py monitor {experiment_id}")

    finally:
        scheduler.close()


# ----------------------------
# Monitor Loop
# ----------------------------
def monitor_experiment_loop(
    scheduler: Scheduler,
    experiment_id: str,
    interval: int = 5
):
    try:
        while True:
            status = scheduler.monitor_experiment(experiment_id)

            if 'error' in status:
                print(f"Error: {status['error']}")
                break

            print("\033[H\033[J", end="")  # clear screen

            print(f"Experiment ID : {experiment_id}")
            print(f"Status        : {status['status']}")
            print(f"Progress      : {status['progress']}")
            print(f"Best Score    : {status['best_score']:.4f}" if status['best_score'] else "Best Score    : N/A")
            print(f"Avg Score     : {status['avg_score']:.4f}" if status['avg_score'] else "Avg Score     : N/A")

            if status.get('best_params'):
                print("\nBest Parameters:")
                for k, v in status['best_params'].items():
                    print(f"  {k}: {v}")

            if status['status'] == 'completed':
                print("\n✓ Experiment completed")
                break

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nMonitoring stopped")


# ----------------------------
# Monitor (Single / Follow)
# ----------------------------
def monitor_experiment(args):
    scheduler = Scheduler(
        rabbitmq_host=args.rabbitmq_host,
        postgres_host=args.postgres_host,
        postgres_db=args.postgres_db,
        postgres_user=args.postgres_user,
        postgres_password=args.postgres_password
    )

    try:
        scheduler.connect()

        if args.follow:
            monitor_experiment_loop(
                scheduler,
                args.experiment_id,
                args.interval
            )
        else:
            status = scheduler.monitor_experiment(args.experiment_id)

            if 'error' in status:
                print(f"Error: {status['error']}")
                sys.exit(1)

            print(f"Experiment ID : {args.experiment_id}")
            print(f"Status        : {status['status']}")
            print(f"Progress      : {status['progress']}")
            print(f"Best Score    : {status['best_score']:.4f}" if status['best_score'] else "Best Score    : N/A")
            print(f"Avg Score     : {status['avg_score']:.4f}" if status['avg_score'] else "Avg Score     : N/A")

            if status.get('best_params'):
                print("\nBest Parameters:")
                for k, v in status['best_params'].items():
                    print(f"  {k}: {v}")

    finally:
        scheduler.close()


# ----------------------------
# Results
# ----------------------------
def get_results(args):
    scheduler = Scheduler(
        rabbitmq_host=args.rabbitmq_host,
        postgres_host=args.postgres_host,
        postgres_db=args.postgres_db,
        postgres_user=args.postgres_user,
        postgres_password=args.postgres_password
    )

    try:
        scheduler.connect()

        if args.best:
            result = scheduler.get_best_result(args.experiment_id)
            if not result:
                print("No results found")
                sys.exit(1)

            print(f"\nBest Result — Experiment {args.experiment_id}")
            print(f"Score         : {result['score']:.4f}")
            print(f"Time          : {result['execution_time']:.2f}s")
            print(f"Worker        : {result['worker_id']}")

            print("\nParameters:")
            for k, v in result['params'].items():
                print(f"  {k}: {v}")

            print("\nMetrics:")
            if result.get("metrics"):
                for k, v in result["metrics"].items():
                    try:
                        print(f"  {k}: {float(v):.4f}")
                    except Exception:
                        print(f"  {k}: {v}")
            else:
                print("  No additional metrics available")

        else:
            with scheduler.db_conn.cursor() as cursor:
                cursor.execute("""
                    SELECT job_id, score, execution_time, created_at
                    FROM results
                    WHERE experiment_id = %s
                    ORDER BY score DESC
                    LIMIT %s
                """, (args.experiment_id, args.limit))

                rows = cursor.fetchall()
                if not rows:
                    print("No results found")
                    return

                table = [
                    [r[0][:8], f"{r[1]:.4f}", f"{r[2]:.2f}", r[3].strftime('%Y-%m-%d %H:%M:%S')]
                    for r in rows
                ]

                print(tabulate(
                    table,
                    headers=["Job ID", "Score", "Time (s)", "Created At"],
                    tablefmt="grid"
                ))

    finally:
        scheduler.close()


# ----------------------------
# List Experiments
# ----------------------------
def list_experiments(args):
    scheduler = Scheduler(
        rabbitmq_host=args.rabbitmq_host,
        postgres_host=args.postgres_host,
        postgres_db=args.postgres_db,
        postgres_user=args.postgres_user,
        postgres_password=args.postgres_password
    )

    try:
        scheduler.connect()

        with scheduler.db_conn.cursor() as cursor:
            cursor.execute("""
                SELECT experiment_id, model_type, search_method,
                       status, total_jobs, completed_jobs,
                       best_score, created_at
                FROM experiments
                ORDER BY created_at DESC
                LIMIT %s
            """, (args.limit,))

            rows = cursor.fetchall()
            if not rows:
                print("No experiments found")
                return

            table = [
                [
                    r[0][:8],
                    r[1],
                    r[2],
                    r[3],
                    f"{r[5]}/{r[4]}",
                    f"{r[6]:.4f}" if r[6] else "N/A",
                    r[7].strftime('%Y-%m-%d %H:%M')
                ]
                for r in rows
            ]

            print(tabulate(
                table,
                headers=["ID", "Model", "Method", "Status", "Progress", "Best", "Created"],
                tablefmt="grid"
            ))

    finally:
        scheduler.close()


# ----------------------------
# Main
# ----------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Distributed Hyperparameter Tuning Framework"
    )

    parser.add_argument('--rabbitmq-host', default='rabbitmq')
    parser.add_argument('--postgres-host', default='postgres')
    parser.add_argument('--postgres-db', default='tuning_results')
    parser.add_argument('--postgres-user', default='postgres')
    parser.add_argument('--postgres-password', default='postgres')

    subparsers = parser.add_subparsers(dest='command')

    create_p = subparsers.add_parser('create')
    create_p.add_argument('config')
    create_p.add_argument('--monitor', action='store_true')
    create_p.set_defaults(func=create_experiment)

    monitor_p = subparsers.add_parser('monitor')
    monitor_p.add_argument('experiment_id')
    monitor_p.add_argument('-f', '--follow', action='store_true')
    monitor_p.add_argument('-i', '--interval', type=int, default=5)
    monitor_p.set_defaults(func=monitor_experiment)

    results_p = subparsers.add_parser('results')
    results_p.add_argument('experiment_id')
    results_p.add_argument('--best', action='store_true')
    results_p.add_argument('--limit', type=int, default=10)
    results_p.set_defaults(func=get_results)

    list_p = subparsers.add_parser('list')
    list_p.add_argument('--limit', type=int, default=20)
    list_p.set_defaults(func=list_experiments)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
