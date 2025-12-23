# E2E Tests

This directory contains end-to-end test specifications for the Event Enrollment System.

## Structure

```
e2e-tests/
├── specs/
│   └── enrollment-flow.spec.js   # Example E2E test patterns
├── package.json
└── README.md
```

## Setup

1. Install dependencies (once your testing library is packaged):

```bash
npm install
```

2. Update `package.json` to reference your actual testing library:

```json
{
  "dependencies": {
    "your-e2e-testing-library": "^1.0.0"
  }
}
```

## Test Scenarios

The example test file (`specs/enrollment-flow.spec.js`) demonstrates testing patterns for:

### 1. Complete Enrollment Flow

- User registration and authentication
- Event enrollment via API
- RabbitMQ message verification
- Database state assertions

### 2. Admin Approval Workflow

- Admin authentication
- Enrollment approval/rejection
- Async notification verification
- Permission-based access control

### 3. Race Conditions

- Concurrent enrollments by multiple users
- Duplicate enrollment prevention
- Database integrity under load

### 4. Failure Scenarios

- Non-existent event handling
- Unauthorized access attempts
- Invalid token handling
- Service unavailability (RabbitMQ down)

## Configuration

Environment variables:

- `API_URL`: Backend API URL (default: http://localhost:8000)
- `DB_HOST`: PostgreSQL host (default: localhost)
- `RABBITMQ_URL`: RabbitMQ connection URL (default: amqp://guest:guest@localhost:5672/)

## Running Tests

```bash
npm test
```

## Notes

The example test file uses **commented pseudo-code** to demonstrate usage patterns. Once your testing library is packaged and installed, uncomment the code and adapt the syntax to match your actual library API.

Key library features expected:

- `TestRunner`: Test orchestration with describe/test/beforeAll/afterAll
- `api`: Fluent HTTP client with chainable assertions
- `db`: Database helper for queries and state verification
- `mq`: RabbitMQ client for message assertions
- `expect`: Assertion library

## Writing New Tests

When writing new tests:

1. Follow the setup/teardown pattern (beforeAll, beforeEach, afterEach, afterAll)
2. Clean up test data after each test
3. Use unique identifiers (timestamps) for test data
4. Test both happy paths and error scenarios
5. Verify async workflows (API → RabbitMQ → Worker → Database)
6. Include database assertions to verify state changes
7. Test race conditions and concurrent operations
