import asyncio
import json
import os
from aio_pika import connect_robust, Message, ExchangeType
from aio_pika.abc import AbstractIncomingMessage
from database import SessionLocal
from datetime import datetime

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

class NotificationWorker:
    def __init__(self):
        self.connection = None
        self.channel = None
    
    async def connect(self):
        """Connect to RabbitMQ"""
        print(f"Connecting to RabbitMQ at {RABBITMQ_URL}...")
        self.connection = await connect_robust(RABBITMQ_URL)
        self.channel = await self.connection.channel()
        await self.channel.set_qos(prefetch_count=10)
        print("Connected to RabbitMQ")
    
    async def handle_enrollment_created(self, message: AbstractIncomingMessage):
        """Handle enrollment.created event"""
        async with message.process():
            try:
                data = json.loads(message.body.decode())
                print(f"[enrollment.created] Processing: {data}")
                
                enrollment_id = data.get('enrollmentId')
                user_id = data.get('userId')
                event_id = data.get('eventId')
                
                # Simulate sending email notification
                print(f"📧 Sending email to user {user_id}: Your enrollment (ID: {enrollment_id}) for event {event_id} has been submitted and is pending approval.")
                
                # In a real system, you would:
                # - Fetch user email from database
                # - Send actual email via SMTP
                # - Log to notification service
                
            except Exception as e:
                print(f"Error handling enrollment.created: {e}")
    
    async def handle_enrollment_approved(self, message: AbstractIncomingMessage):
        """Handle enrollment.approved event"""
        async with message.process():
            try:
                data = json.loads(message.body.decode())
                print(f"[enrollment.approved] Processing: {data}")
                
                enrollment_id = data.get('enrollmentId')
                user_id = data.get('userId')
                event_id = data.get('eventId')
                
                # Simulate sending approval email
                print(f"✅ Sending email to user {user_id}: Your enrollment (ID: {enrollment_id}) for event {event_id} has been APPROVED!")
                
                # Update database if needed (status is already updated by API)
                # This is for demonstration of worker updating DB
                db = SessionLocal()
                try:
                    from sqlalchemy import text
                    result = db.execute(
                        text("UPDATE enrollments SET updated_at = :now WHERE id = :id"),
                        {"now": datetime.utcnow(), "id": enrollment_id}
                    )
                    db.commit()
                    print(f"Updated enrollment {enrollment_id} timestamp")
                except Exception as db_error:
                    print(f"Database update error: {db_error}")
                    db.rollback()
                finally:
                    db.close()
                
            except Exception as e:
                print(f"Error handling enrollment.approved: {e}")
    
    async def handle_enrollment_rejected(self, message: AbstractIncomingMessage):
        """Handle enrollment.rejected event"""
        async with message.process():
            try:
                data = json.loads(message.body.decode())
                print(f"[enrollment.rejected] Processing: {data}")
                
                enrollment_id = data.get('enrollmentId')
                user_id = data.get('userId')
                event_id = data.get('eventId')
                
                # Simulate sending rejection email
                print(f"❌ Sending email to user {user_id}: Your enrollment (ID: {enrollment_id}) for event {event_id} has been REJECTED.")
                
                # Update database timestamp
                db = SessionLocal()
                try:
                    from sqlalchemy import text
                    result = db.execute(
                        text("UPDATE enrollments SET updated_at = :now WHERE id = :id"),
                        {"now": datetime.utcnow(), "id": enrollment_id}
                    )
                    db.commit()
                    print(f"Updated enrollment {enrollment_id} timestamp")
                except Exception as db_error:
                    print(f"Database update error: {db_error}")
                    db.rollback()
                finally:
                    db.close()
                
            except Exception as e:
                print(f"Error handling enrollment.rejected: {e}")
    
    async def start_consuming(self):
        """Start consuming messages from queues"""
        await self.connect()
        
        # Consume from enrollment.created queue
        queue_created = await self.channel.declare_queue('enrollment.created', durable=True)
        await queue_created.consume(self.handle_enrollment_created)
        print("Listening on queue: enrollment.created")
        
        # Consume from enrollment.approved queue
        queue_approved = await self.channel.declare_queue('enrollment.approved', durable=True)
        await queue_approved.consume(self.handle_enrollment_approved)
        print("Listening on queue: enrollment.approved")
        
        # Consume from enrollment.rejected queue
        queue_rejected = await self.channel.declare_queue('enrollment.rejected', durable=True)
        await queue_rejected.consume(self.handle_enrollment_rejected)
        print("Listening on queue: enrollment.rejected")
        
        print("Notification Worker is running. Waiting for messages...")
        
        # Keep the worker running
        try:
            await asyncio.Future()
        except KeyboardInterrupt:
            print("\nShutting down worker...")
            await self.connection.close()

async def main():
    worker = NotificationWorker()
    await worker.start_consuming()

if __name__ == "__main__":
    print("Starting Notification Worker...")
    asyncio.run(main())
