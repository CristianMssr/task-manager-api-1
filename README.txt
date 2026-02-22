# Task Manager API

A comprehensive REST API for task management with user authentication, built with modern Python technologies.

## Tech Stack
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy** - SQL toolkit and ORM for database operations
- **PostgreSQL** - Production-ready relational database
- **Python 3.12** - Modern Python with type hints and async support
- **Docker** - Containerization for development and deployment
- **Pydantic** - Data validation and serialization
- **JWT** - Secure token-based authentication
- **pytest** - Comprehensive testing framework

## Features

### Authentication
- User registration with email validation
- Secure password hashing with bcrypt
- JWT token-based authentication
- Protected routes with authorization

### Task Management
- Create, read, update, delete tasks
- Partial task updates (PATCH support)
- User-specific task isolation
- Task completion tracking

### API Features
- Automatic OpenAPI documentation at `/docs`
- Request/response validation
- Comprehensive error handling
- Proper HTTP status codes
- CORS support

## Project Structure

```
Task Manager API/
├── app/
│   ├── api/
│   │   ├── routes/          # API endpoints
│   │   │   ├── auth.py      # Authentication routes
│   │   │   └── tasks.py     # Task management routes
│   │   └── deps.py         # Dependencies (database, auth)
│   ├── core/
│   │   └── security.py      # Security utilities (JWT, hashing)
│   ├── crud/
│   │   ├── user.py          # User CRUD operations
│   │   └── task.py          # Task CRUD operations
│   ├── models/
│   │   ├── user.py          # User database model
│   │   └── task.py          # Task database model
│   ├── schemas/
│   │   ├── user.py          # User Pydantic schemas
│   │   └── task.py          # Task Pydantic schemas
│   ├── db/
│   │   └── session.py       # Database session configuration
│   └── main.py             # FastAPI application entry point
├── tests/
│   ├── conftest.py          # Test configuration and fixtures
│   ├── test_auth.py         # Authentication tests
│   └── test_tasks.py        # Task management tests
├── docker-compose.yml        # Docker development environment
├── Dockerfile              # Docker image configuration
├── requirements.txt         # Python dependencies
└── pytest.ini            # pytest configuration
```

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Git

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Task Manager API"
   ```

2. **Start the development environment**
   ```bash
   docker-compose up -d
   ```

3. **Access the API**
   - API Documentation: http://localhost:8000/docs
   - API Root: http://localhost:8000
   - Health Check: http://localhost:8000/

### Development Workflow

1. **Make changes to code**
2. **Rebuild and restart services**
   ```bash
   docker-compose up -d --build
   ```
3. **Run tests**
   ```bash
   docker-compose exec api pytest tests/ -v
   ```

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login-json` - User login

### Tasks
- `GET /tasks/` - Get user's tasks
- `POST /tasks/` - Create new task
- `GET /tasks/{task_id}` - Get specific task
- `PUT /tasks/{task_id}` - Update task (full)
- `PATCH /tasks/{task_id}` - Update task (partial)
- `DELETE /tasks/{task_id}` - Delete task

## Testing

The project includes a comprehensive test suite with 12 tests covering:

- **Authentication Tests** (4 tests)
  - User registration and validation
  - Login functionality
  - Error handling

- **Task Management Tests** (8 tests)
  - CRUD operations
  - Authorization and security
  - Error scenarios

### Running Tests

```bash
# Run all tests
docker-compose exec api pytest tests/ -v

# Run specific test file
docker-compose exec api pytest tests/test_auth.py -v

# Run specific test
docker-compose exec api pytest tests/test_auth.py::TestAuth::test_register_user_success -v
```

## Security Features

- **Password Security**: bcrypt hashing with salt
- **JWT Authentication**: Secure token-based auth
- **Input Validation**: Pydantic schema validation
- **SQL Injection Protection**: SQLAlchemy ORM
- **User Isolation**: Users can only access their own data

## Environment Variables

The application uses the following environment variables (configured in docker-compose.yml):

- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing secret (development only)

## Deployment

### Docker Deployment
The application is fully containerized and ready for deployment:

1. **Build production image**
   ```bash
   docker build -t task-manager-api .
   ```

2. **Run with production database**
   ```bash
   docker run -d \
     -p 8000:8000 \
     -e DATABASE_URL="postgresql://user:pass@host:5432/dbname" \
     -e SECRET_KEY="your-production-secret" \
     task-manager-api
   ```

### Production Considerations
- Use environment-specific secrets
- Set up proper database backups
- Configure monitoring and logging
- Use HTTPS in production
- Set up reverse proxy (nginx)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please use the project's issue tracker.
