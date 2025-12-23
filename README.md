# Event Enrollment System - E2E Testing Demo App

A dummy application demonstrating event enrollment workflows with microservices architecture, designed to showcase E2E testing library capabilities.

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌────────────────┐
│   Frontend  │─────▶│  Backend API │─────▶│   PostgreSQL   │
│   (React)   │      │  (FastAPI)   │      │                │
└─────────────┘      └──────────────┘      └────────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │   RabbitMQ   │
                     └──────────────┘
                            │
                            ▼
                     ┌──────────────┐      ┌────────────────┐
                     │ Notification │─────▶│   PostgreSQL   │
                     │    Worker    │      │                │
                     └──────────────┘      └────────────────┘
```

## Services

### Backend API (Port 8000)

- User registration and authentication (JWT)
- Event management (create, list, view)
- Enrollment management (create, approve, reject)
- Publishes events to RabbitMQ on enrollment actions

### Notification Worker

- Consumes RabbitMQ messages
- Sends mock email notifications
- Updates enrollment status in database

### Frontend (Port 5173)

- Event browsing and details
- User enrollment submission
- User dashboard (my enrollments)
- Admin panel (event creation, approval queue)

### Infrastructure

- **PostgreSQL** (Port 5432): Database for users, events, enrollments
- **RabbitMQ** (Port 5672, Management UI: 15672): Message queue for async notifications

## Prerequisites

- Docker
- Docker Compose

## Quick Start

1. Clone the repository and navigate to the project directory:

```bash
cd "c:\Users\Dina\Tesvolt\dummy testing"
```

2. Start all services:

```bash
docker-compose up --build
```

3. Access the services:
   - **Frontend**: http://localhost:5173
   - **Backend API**: http://localhost:8000
   - **API Docs**: http://localhost:8000/docs
   - **RabbitMQ Management**: http://localhost:15672 (guest/guest)

## Default Credentials

**Admin User:**

- Email: `admin@example.com`
- Password: `admin123`

**Regular User:**

- Email: `user@example.com`
- Password: `user123`

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token

### Users

- `GET /api/users` - List all users
- `GET /api/users/{id}` - Get user by ID

### Events

- `GET /api/events` - List all events
- `GET /api/events/{id}` - Get event details
- `POST /api/events` - Create event (admin only)

### Enrollments

- `GET /api/enrollments` - List enrollments (own or all if admin)
- `POST /api/enrollments` - Enroll in event
- `PATCH /api/enrollments/{id}/approve` - Approve enrollment (admin only)
- `PATCH /api/enrollments/{id}/reject` - Reject enrollment (admin only)

## Message Flow

### Enrollment Created

```json
{
  "event": "enrollment.created",
  "enrollmentId": 1,
  "userId": 2,
  "eventId": 3,
  "timestamp": "2025-11-28T12:00:00Z"
}
```

### Enrollment Approved

```json
{
  "event": "enrollment.approved",
  "enrollmentId": 1,
  "userId": 2,
  "eventId": 3,
  "timestamp": "2025-11-28T12:05:00Z"
}
```

### Enrollment Rejected

```json
{
  "event": "enrollment.rejected",
  "enrollmentId": 1,
  "userId": 2,
  "eventId": 3,
  "timestamp": "2025-11-28T12:05:00Z"
}
```

## E2E Testing

The `e2e-tests/` folder contains example test specifications demonstrating how to test this application using your E2E testing library.

Example test scenarios covered:

- Complete enrollment flow (user → API → RabbitMQ → worker → notification)
- Admin approval workflow
- Race conditions (concurrent enrollments)
- Failure scenarios (queue delays, worker crashes)

See `e2e-tests/specs/enrollment-flow.spec.js` for usage patterns.

## Database Schema

### Users Table

- `id` (PRIMARY KEY)
- `email` (UNIQUE)
- `password_hash`
- `is_admin` (BOOLEAN)
- `created_at`

### Events Table

- `id` (PRIMARY KEY)
- `name`
- `description`
- `event_date`
- `created_at`

### Enrollments Table

- `id` (PRIMARY KEY)
- `user_id` (FOREIGN KEY → users)
- `event_id` (FOREIGN KEY → events)
- `status` (ENUM: 'pending', 'approved', 'rejected')
- `created_at`
- `updated_at`

## Development

To stop all services:

```bash
docker-compose down
```

To view logs:

```bash
docker-compose logs -f [service-name]
```

To rebuild a specific service:

```bash
docker-compose up --build [service-name]
```

## Testable Scenarios

This application is designed to demonstrate various E2E testing patterns:

1. **API Testing**: REST endpoint validation, authentication flows
2. **Database Assertions**: Verify data persistence and state changes
3. **Message Queue Verification**: Assert messages published and consumed
4. **Async Workflows**: Test approval flows with queue processing
5. **Race Conditions**: Concurrent enrollment attempts
6. **Error Handling**: Network failures, queue unavailability, database errors
7. **UI Integration**: Frontend interactions triggering backend workflows

## License

MIT
