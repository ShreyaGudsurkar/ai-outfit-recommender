import json
import os
import time
import uuid
import logging
import pika
from prometheus_client import Counter, Histogram

logger = logging.getLogger("RabbitMQRPCClient")

# Declare Prometheus metrics for RabbitMQ RPC calls
RABBITMQ_RPC_DURATION = Histogram(
    "rabbitmq_rpc_duration_seconds",
    "Time spent waiting for RabbitMQ RPC response in seconds",
    ["queue"]
)

RABBITMQ_RPC_ERRORS = Counter(
    "rabbitmq_rpc_errors_total",
    "Total number of failed RabbitMQ RPC calls",
    ["queue"]
)

class RabbitMQRPCClient:
    def __init__(self):
        self.host = os.getenv("RABBITMQ_HOST", "localhost")
        
        # Connect to RabbitMQ with simple retry logic
        connection_established = False
        last_exception = None
        logger.info(f"Connecting to RabbitMQ at {self.host}...")
        for i in range(5):
            try:
                self.connection = pika.BlockingConnection(
                    pika.ConnectionParameters(host=self.host, heartbeat=600, blocked_connection_timeout=300)
                )
                self.channel = self.connection.channel()
                connection_established = True
                logger.info("Successfully connected to RabbitMQ.")
                break
            except Exception as e:
                last_exception = e
                logger.warning(f"Connection attempt {i+1}/5 failed: {e}. Retrying in 2 seconds...")
                time.sleep(2)
                
        if not connection_established:
            logger.error(f"Failed to connect to RabbitMQ at {self.host} after 5 attempts.")
            raise Exception(f"Failed to connect to RabbitMQ at {self.host}: {last_exception}")

        # Declare callback queue for RPC responses

        result = self.channel.queue_declare(queue='', exclusive=True)
        self.callback_queue = result.method.queue
        
        self.channel.basic_consume(
            queue=self.callback_queue,
            on_message_callback=self.on_response,
            auto_ack=True
        )
        self.response = None
        self.corr_id = None

    def on_response(self, ch, method, props, body):
        if self.corr_id == props.correlation_id:
            self.response = body

    def call(self, payload: dict, timeout: float = 30.0) -> dict:
        self.response = None
        self.corr_id = str(uuid.uuid4())
        
        # Ensure target queue exists
        self.channel.queue_declare(queue='image_analysis_queue', durable=True)
        
        logger.info(f"Publishing RPC task with correlation_id: {self.corr_id} to image_analysis_queue")
        # Publish request message
        self.channel.basic_publish(
            exchange='',
            routing_key='image_analysis_queue',
            properties=pika.BasicProperties(
                reply_to=self.callback_queue,
                correlation_id=self.corr_id,
            ),
            body=json.dumps(payload)
        )
        
        # Wait for reply
        start_time = time.time()
        try:
            while self.response is None:
                self.connection.process_data_events(time_limit=1)
                if time.time() - start_time > timeout:
                    logger.error(f"RPC call timed out for task {self.corr_id} after {timeout} seconds.")
                    self.close()
                    raise TimeoutError("RabbitMQ RPC call timed out waiting for worker response.")
        except Exception as err:
            RABBITMQ_RPC_DURATION.labels(queue="image_analysis_queue").observe(time.time() - start_time)
            RABBITMQ_RPC_ERRORS.labels(queue="image_analysis_queue").inc()
            raise err
        
        RABBITMQ_RPC_DURATION.labels(queue="image_analysis_queue").observe(time.time() - start_time)

        logger.info(f"Received RPC response for task {self.corr_id}")
        self.close()
        return json.loads(self.response)


    def close(self):
        try:
            if self.connection and not self.connection.is_closed:
                self.connection.close()
        except Exception:
            pass
