"""
Scheduler Service - Dispatches hyperparameter tuning jobs to worker nodes
"""
import json
import logging
import time
import uuid
from typing import Dict, List, Any

import pika
import psycopg2
from psycopg2.extras import RealDictCursor

import itertools
import numpy as np
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from scipy.stats import norm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# -------------------- Hyperparameter Space --------------------

class HyperparameterSpace:
    def __init__(self, param_grid: Dict[str, List[Any]]):
        self.param_grid = param_grid
        self.param_names = list(param_grid.keys())
        self.param_values = list(param_grid.values())

    def grid_search_combinations(self) -> List[Dict[str, Any]]:
        combos = itertools.product(*self.param_values)
        return [dict(zip(self.param_names, c)) for c in combos]

    def random_sample(self, n_samples: int = 1) -> List[Dict[str, Any]]:
        samples = []
        for _ in range(n_samples):
            sample = {k: np.random.choice(v) for k, v in self.param_grid.items()}
            samples.append(sample)
        return samples


# -------------------- Bayesian Optimizer --------------------

class BayesianOptimizer:
    def __init__(self, param_space: HyperparameterSpace, n_initial: int = 5):
        self.param_space = param_space
        self.n_initial = n_initial
        self.gp = GaussianProcessRegressor(
            kernel=Matern(nu=2.5),
            normalize_y=True,
            n_restarts_optimizer=5
        )
        self.X_observed = []
        self.y_observed = []

    def _params_to_array(self, params: Dict[str, Any]) -> np.ndarray:
        arr = []
        for name in self.param_space.param_names:
            values = self.param_space.param_grid[name]
            v = params[name]
            arr.append(float(values.index(v)) if not isinstance(v, (int, float)) else float(v))
        return np.array(arr)

    def suggest_next(self) -> Dict[str, Any]:
        if len(self.X_observed) < self.n_initial:
            return self.param_space.random_sample(1)[0]

        X = np.array(self.X_observed)
        y = np.array(self.y_observed)
        self.gp.fit(X, y)

        best_y = np.max(y)
        candidates = self.param_space.random_sample(100)

        best_ei = -np.inf
        best_candidate = None

        for c in candidates:
            x = self._params_to_array(c).reshape(1, -1)
            mu, sigma = self.gp.predict(x, return_std=True)

            if sigma[0] == 0:
                continue

            z = (mu[0] - best_y) / sigma[0]
            ei = (mu[0] - best_y) * norm.cdf(z) + sigma[0] * norm.pdf(z)

            if ei > best_ei:
                best_ei = ei
                best_candidate = c

        return best_candidate or self.param_space.random_sample(1)[0]

    def update(self, params: Dict[str, Any], score: float):
        self.X_observed.append(self._params_to_array(params))
        self.y_observed.append(score)


# -------------------- Scheduler --------------------

class Scheduler:
    def __init__(
        self,
        rabbitmq_host="rabbitmq",
        postgres_host="postgres",
        postgres_db="tuning_results",
        postgres_user="postgres",
        postgres_password="postgres",
    ):
        self.rabbitmq_host = rabbitmq_host
        self.postgres_config = {
            "host": postgres_host,
            "database": postgres_db,
            "user": postgres_user,
            "password": postgres_password,
        }

    def connect(self):
        # RabbitMQ
        for _ in range(30):
            try:
                self.connection = pika.BlockingConnection(
                    pika.ConnectionParameters(
                        host=self.rabbitmq_host,
                        credentials=pika.PlainCredentials("guest", "guest"),
                        heartbeat=600,
                        blocked_connection_timeout=300,
                    )
                )
                self.channel = self.connection.channel()
                self.channel.queue_declare(queue="tuning_jobs", durable=True)
                logger.info("Scheduler connected to RabbitMQ")
                break
            except Exception:
                time.sleep(2)

        # PostgreSQL
        for _ in range(30):
            try:
                self.db_conn = psycopg2.connect(**self.postgres_config)
                self._init_db()
                logger.info("Scheduler connected to PostgreSQL")
                break
            except Exception:
                time.sleep(2)

    def _init_db(self):
        with self.db_conn.cursor() as c:
            c.execute("""
                CREATE TABLE IF NOT EXISTS experiments (
                    experiment_id TEXT PRIMARY KEY,
                    model_type TEXT,
                    search_method TEXT,
                    status TEXT,
                    total_jobs INT,
                    completed_jobs INT DEFAULT 0,
                    best_score FLOAT,
                    best_params JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            c.execute("""
                CREATE TABLE IF NOT EXISTS results (
                    id SERIAL PRIMARY KEY,
                    experiment_id TEXT,
                    job_id TEXT UNIQUE,
                    params JSONB,
                    score FLOAT,
                    metrics JSONB,
                    execution_time FLOAT,
                    worker_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.db_conn.commit()

    def create_experiment(self, config: Dict[str, Any]) -> str:
        exp_id = str(uuid.uuid4())
        space = HyperparameterSpace(config["param_grid"])

        total_jobs = (
            len(space.grid_search_combinations())
            if config["search_method"] == "grid"
            else config.get("n_iterations", 50)
        )

        with self.db_conn.cursor() as c:
            c.execute("""
                INSERT INTO experiments
                (experiment_id, model_type, search_method, status, total_jobs)
                VALUES (%s, %s, %s, 'running', %s)
            """, (exp_id, config["model_type"], config["search_method"], total_jobs))
            self.db_conn.commit()

        return exp_id

    def dispatch_jobs(self, exp_id: str, config: Dict[str, Any]):
        space = HyperparameterSpace(config["param_grid"])

        if config["search_method"] == "grid":
            params_list = space.grid_search_combinations()
        else:
            optimizer = BayesianOptimizer(space)
            params_list = [optimizer.suggest_next() for _ in range(config.get("n_iterations", 50))]

        for p in params_list:
            job = {
                "job_id": str(uuid.uuid4()),
                "experiment_id": exp_id,
                "model_type": config["model_type"],
                "params": p,
                "data_config": config.get("data_config", {}),
            }
            self.channel.basic_publish(
                exchange="",
                routing_key="tuning_jobs",
                body=json.dumps(job),
                properties=pika.BasicProperties(delivery_mode=2),
            )

    # ✅ -------- FIX ADDED HERE --------
    def monitor_experiment(self, experiment_id: str) -> Dict[str, Any]:
        """Return current experiment status (used by CLI)"""
        with self.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT experiment_id, status, total_jobs, completed_jobs,
                       best_score, best_params
                FROM experiments
                WHERE experiment_id = %s
            """, (experiment_id,))
            exp = cursor.fetchone()

            if not exp:
                return {"error": "Experiment not found"}

            cursor.execute("""
                SELECT COUNT(*) AS completed,
                       MAX(score) AS best_score,
                       AVG(score) AS avg_score
                FROM results
                WHERE experiment_id = %s
            """, (experiment_id,))
            stats = cursor.fetchone()

            return {
                "experiment_id": experiment_id,
                "status": exp["status"],
                "progress": f"{stats['completed']}/{exp['total_jobs']}",
                "best_score": stats["best_score"],
                "avg_score": stats["avg_score"],
                "best_params": exp["best_params"],
            }

    def close(self):
        if self.connection:
            self.connection.close()
        if self.db_conn:
            self.db_conn.close()
