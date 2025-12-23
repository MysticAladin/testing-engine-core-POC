import pika
import json
import os
from datetime import datetime

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

class RabbitMQPublisher:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.enabled = False
        self.connect()
    
    def connect(self):
        try:
            parameters = pika.URLParameters(RABBITMQ_URL)
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare exchange and queues
            self.channel.exchange_declare(
                exchange='enrollment_events',
                exchange_type='topic',
                durable=True
            )
            
            # Declare queues
            queues = [
                'enrollment.created',
                'enrollment.approved',
                'enrollment.rejected'
            ]
            
            for queue_name in queues:
                self.channel.queue_declare(queue=queue_name, durable=True)
                self.channel.queue_bind(
                    exchange='enrollment_events',
                    queue=queue_name,
                    routing_key=queue_name
                )
            
            self.enabled = True
            print("✅ RabbitMQ connected successfully")
        except Exception as e:
            print(f"⚠️  RabbitMQ not available: {e}")
            print("   App will continue without notifications")
            self.enabled = False
    
    def publish_message(self, routing_key: str, message: dict):
        if not self.enabled:
            print(f"📧 [Simulated] Would publish to {routing_key}: {message}")
            return
        
        try:
            if not self.connection or self.connection.is_closed:
                self.connect()
            
            if not self.enabled:
                return
            
            message['timestamp'] = datetime.utcnow().isoformat()
            
            self.channel.basic_publish(
                exchange='enrollment_events',
                routing_key=routing_key,
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Make message persistent
                    content_type='application/json'
                )
            )
            print(f"Published message to {routing_key}: {message}")
        except Exception as e:
            print(f"⚠️  Failed to publish message: {e}")
            self.enabled = False
    
    def close(self):
        if self.connection and not self.connection.is_closed:
            self.connection.close()

# Singleton instance
rabbitmq_publisher = RabbitMQPublisher()
