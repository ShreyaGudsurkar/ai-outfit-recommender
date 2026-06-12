import base64
import json
import os
import sys
import time
import logging
import pika

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("worker")

# Add current directory to path so imports work correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the clothing analyzer
from models.clothing_analyzer import ClothingAnalyzer

def main():
    host = os.getenv("RABBITMQ_HOST", "localhost")
    logger.info(f"Worker starting up. Connecting to RabbitMQ at {host}...")
    
    # Connection retry loop
    connection = None
    for i in range(10):
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=host, heartbeat=600, blocked_connection_timeout=300)
            )
            break
        except Exception as e:
            logger.warning(f"RabbitMQ not available (attempt {i+1}/10). Retrying in 3 seconds... Error: {e}")
            time.sleep(3)
            
    if not connection:
        logger.error("Could not connect to RabbitMQ, exiting.")
        sys.exit(1)
        
    channel = connection.channel()
    channel.queue_declare(queue='image_analysis_queue', durable=True)
    
    logger.info("Loading CLIP / SigLIP Models in Worker...")
    analyzer = ClothingAnalyzer()
    logger.info("CLIP / SigLIP Models loaded successfully! Listening for tasks...")
    
    def on_request(ch, method, props, body):
        logger.info(f"Received task with correlation_id: {props.correlation_id}")
        response_data = {"success": False, "error": "Unknown error"}
        
        try:
            payload = json.loads(body)
            img_b64 = payload.get("image_bytes_b64")
            filename = payload.get("filename")
            
            if not img_b64:
                raise ValueError("No image data provided in payload")
                
            # Decode image bytes
            image_bytes = base64.b64decode(img_b64)
            
            # Analyze image
            result = analyzer.analyze_image_from_bytes(image_bytes, filename)
            
            if result:
                response_data = result
                response_data["success"] = True
            else:
                response_data = {"success": False, "error": "Analysis returned empty result"}
                
        except Exception as e:
            logger.error(f"Error processing task {props.correlation_id}: {e}")
            response_data = {"success": False, "error": str(e)}
            
        # Send response back to reply_to queue
        try:
            ch.basic_publish(
                exchange='',
                routing_key=props.reply_to,
                properties=pika.BasicProperties(correlation_id=props.correlation_id),
                body=json.dumps(response_data)
            )
            ch.basic_ack(delivery_tag=method.delivery_tag)
            logger.info(f"Task {props.correlation_id} processed and acknowledged.")
        except Exception as pub_err:
            logger.error(f"Failed to send response/ack for task {props.correlation_id}: {pub_err}")
            
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='image_analysis_queue', on_message_callback=on_request)
    
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        logger.info("Worker shutting down...")
        channel.stop_consuming()
        connection.close()

if __name__ == "__main__":
    main()
