"""Initialize SQLite database with schema and seed data"""
from database import Base, engine, SessionLocal, User, Event, Enrollment, EnrollmentStatus
from auth import get_password_hash
from datetime import datetime, timedelta

def init_db():
    """Create tables and seed initial data"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 0:
            print("Database already initialized. Skipping seed data.")
            return
        
        print("Seeding initial data...")
        
        # Create admin user (password: admin123)
        admin = User(
            email="admin@example.com",
            password_hash=get_password_hash("admin123"),
            is_admin=True
        )
        db.add(admin)
        
        # Create regular user (password: user123)
        user = User(
            email="user@example.com",
            password_hash=get_password_hash("user123"),
            is_admin=False
        )
        db.add(user)
        
        db.commit()
        db.refresh(admin)
        db.refresh(user)
        
        # Create sample events
        events = [
            Event(
                name="Tech Conference 2025",
                description="Annual technology conference featuring latest trends in software development",
                event_date=datetime.now() + timedelta(days=17)
            ),
            Event(
                name="Python Workshop",
                description="Hands-on workshop covering advanced Python programming techniques",
                event_date=datetime.now() + timedelta(days=22)
            ),
            Event(
                name="DevOps Meetup",
                description="Monthly meetup for DevOps professionals to share knowledge and experiences",
                event_date=datetime.now() + timedelta(days=12)
            ),
            Event(
                name="AI & Machine Learning Summit",
                description="Explore the future of AI and machine learning with industry experts",
                event_date=datetime.now() + timedelta(days=48)
            )
        ]
        
        for event in events:
            db.add(event)
        
        db.commit()
        
        # Create sample enrollments
        db.refresh(user)
        event1 = db.query(Event).filter(Event.name == "Tech Conference 2025").first()
        event2 = db.query(Event).filter(Event.name == "Python Workshop").first()
        
        enrollment1 = Enrollment(
            user_id=user.id,
            event_id=event1.id,
            status=EnrollmentStatus.APPROVED
        )
        enrollment2 = Enrollment(
            user_id=user.id,
            event_id=event2.id,
            status=EnrollmentStatus.PENDING
        )
        
        db.add(enrollment1)
        db.add(enrollment2)
        db.commit()
        
        print("✅ Database initialized successfully!")
        print(f"   - Admin user: admin@example.com / admin123")
        print(f"   - Regular user: user@example.com / user123")
        print(f"   - Created {len(events)} sample events")
        print(f"   - Created 2 sample enrollments")
        
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
