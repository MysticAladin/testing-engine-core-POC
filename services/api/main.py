from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import timedelta

from database import get_db, User, Event, Enrollment, EnrollmentStatus, Base, engine
from schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    EventCreate, EventResponse,
    EnrollmentCreate, EnrollmentResponse, EnrollmentWithDetails
)
from auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, get_current_admin_user, ACCESS_TOKEN_EXPIRE_MINUTES
)
from rabbitmq_publisher import rabbitmq_publisher

app = FastAPI(title="Event Enrollment API", version="1.0.0")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created/verified")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Auth endpoints
@app.post("/api/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    new_user = User(email=user.email, password_hash=hashed_password, is_admin=False)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/api/auth/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    # Verify user
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# User endpoints
@app.get("/api/users", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    users = db.query(User).all()
    return users

@app.get("/api/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Event endpoints
@app.get("/api/events", response_model=list[EventResponse])
def list_events(db: Session = Depends(get_db)):
    events = db.query(Event).all()
    return events

@app.get("/api/events/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@app.post("/api/events", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    new_event = Event(**event.dict())
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event

# Enrollment endpoints
@app.get("/api/enrollments", response_model=list[EnrollmentWithDetails])
def list_enrollments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.is_admin:
        enrollments = db.query(Enrollment).all()
    else:
        enrollments = db.query(Enrollment).filter(Enrollment.user_id == current_user.id).all()
    return enrollments

@app.post("/api/enrollments", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def create_enrollment(
    enrollment: EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if event exists
    event = db.query(Event).filter(Event.id == enrollment.event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Check if already enrolled
    existing = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.event_id == enrollment.event_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this event")
    
    # Create enrollment
    new_enrollment = Enrollment(
        user_id=current_user.id,
        event_id=enrollment.event_id,
        status=EnrollmentStatus.PENDING
    )
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    
    # Publish message to RabbitMQ
    rabbitmq_publisher.publish_message(
        routing_key='enrollment.created',
        message={
            'event': 'enrollment.created',
            'enrollmentId': new_enrollment.id,
            'userId': new_enrollment.user_id,
            'eventId': new_enrollment.event_id
        }
    )
    
    return new_enrollment

@app.patch("/api/enrollments/{enrollment_id}/approve", response_model=EnrollmentResponse)
def approve_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
    enrollment.status = EnrollmentStatus.APPROVED
    db.commit()
    db.refresh(enrollment)
    
    # Publish message to RabbitMQ
    rabbitmq_publisher.publish_message(
        routing_key='enrollment.approved',
        message={
            'event': 'enrollment.approved',
            'enrollmentId': enrollment.id,
            'userId': enrollment.user_id,
            'eventId': enrollment.event_id
        }
    )
    
    return enrollment

@app.patch("/api/enrollments/{enrollment_id}/reject", response_model=EnrollmentResponse)
def reject_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
    enrollment.status = EnrollmentStatus.REJECTED
    db.commit()
    db.refresh(enrollment)
    
    # Publish message to RabbitMQ
    rabbitmq_publisher.publish_message(
        routing_key='enrollment.rejected',
        message={
            'event': 'enrollment.rejected',
            'enrollmentId': enrollment.id,
            'userId': enrollment.user_id,
            'eventId': enrollment.event_id
        }
    )
    
    return enrollment

@app.get("/")
def root():
    return {"message": "Event Enrollment API", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}
