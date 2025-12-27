"""
Worker Service - Executes hyperparameter tuning jobs
"""
import json
import logging
import time
import socket
import pika
import psycopg2

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Worker:
    def __init__(
        self,
        rabbitmq_host="rabbitmq",
        postgres_host="postgres",
        postgres_db="tuning_results",
        postgres_user="postgres",
        postgres_password="postgres",
    ):
        self.worker_id = socket.gethostname()
        self.rabbitmq_host = rabbitmq_host
        self.postgres_config = {
            "host": postgres_host,
            "database": postgres_db,
            "user": postgres_user,
            "password": postgres_password,
        }

    def connect(self):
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
                self.channel.basic_qos(prefetch_count=1)
                logger.info(f"Worker {self.worker_id} connected to RabbitMQ")
                break
            except Exception:
                time.sleep(2)

        for _ in range(30):
            try:
                self.db = psycopg2.connect(**self.postgres_config)
                logger.info(f"Worker {self.worker_id} connected to PostgreSQL")
                break
            except Exception:
                time.sleep(2)

    def process(self, job):
        X, y = load_iris(return_X_y=True)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

        model = RandomForestClassifier(**job["params"], random_state=42)
        start = time.time()
        model.fit(X_train, y_train)
        score = accuracy_score(y_test, model.predict(X_test))
        exec_time = time.time() - start

        with self.db.cursor() as c:
            try:
                c.execute("""
                    INSERT INTO results
                    (experiment_id, job_id, params, score, execution_time, worker_id)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    job["experiment_id"],
                    job["job_id"],
                    json.dumps(job["params"]),
                    score,
                    exec_time,
                    self.worker_id,
                ))
                c.execute("""
                    UPDATE experiments
                    SET completed_jobs = completed_jobs + 1,
                        best_score = GREATEST(COALESCE(best_score, 0), %s),
                        best_params = %s
                    WHERE experiment_id = %s
                """, (score, json.dumps(job["params"]), job["experiment_id"]))
                self.db.commit()
            except Exception:
                self.db.rollback()
                raise

    def callback(self, ch, method, properties, body):
        job = json.loads(body)
        try:
            self.process(job)
            ch.basic_ack(method.delivery_tag)
        except Exception as e:
            logger.error(e)
            ch.basic_nack(method.delivery_tag, requeue=False)

    def start(self):
        self.channel.basic_consume(queue="tuning_jobs", on_message_callback=self.callback)
        self.channel.start_consuming()


if __name__ == "__main__":
    w = Worker()
    w.connect()
    w.start()
