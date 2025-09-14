# Meeting Room Booking System

A full-stack meeting room booking application built with FastAPI (Python) and Next.js (React) with TypeScript.

## Features

### Core Functionality
- **User Authentication**: Registration, login, and JWT-based authentication
- **Room Management**: View available rooms, admin can add/edit rooms
- **Booking System**: 
  - Book rooms for specific date/time (max 4 hours)
  - No double-bookings (overlap prevention)
  - View and cancel own bookings
  - Admin can view and cancel any booking

### User Roles
- **Regular Users**: Can view rooms, make bookings, manage own bookings
- **Admin Users**: Can manage rooms, view all bookings, cancel any booking

### Technical Features
- **Backend**: FastAPI with fastapi-users, SQLAlchemy, SQLite
- **Frontend**: Next.js 14 with App Router, TypeScript, Tailwind CSS, shadcn/ui
- **Authentication**: JWT tokens with Bearer authentication
- **Database**: SQLite with async SQLAlchemy
- **Docker**: Containerized deployment with docker-compose

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Docker (optional)

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd toluai-assessment
   ```

2. **Backend Setup**
   ```bash
   # Create virtual environment
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   
   # Install dependencies
   pip install -r backend/requirements.txt
   
   # Seed initial data (creates admin user and test rooms)
   cd backend
   python3 seed_data.py
   cd ..
   
   # Start backend server
   python3 -m uvicorn backend.app.main:app --reload --port 8000
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Docker Deployment

```bash
# Start both backend and frontend
docker compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/jwt/login` - Login (returns JWT token)
- `GET /users/me` - Get current user info

### Rooms
- `GET /rooms/public` - Get all rooms (public)
- `GET /rooms` - Get all rooms (admin only)
- `POST /rooms` - Create room (admin only)
- `GET /rooms/{id}` - Get specific room
- `GET /rooms/{id}/availability?date=YYYY-MM-DD` - Get room availability

### Bookings
- `GET /bookings` - Get user's bookings
- `GET /bookings/all` - Get all bookings (admin only)
- `POST /bookings` - Create booking
- `DELETE /bookings/{id}` - Cancel booking

## Database Schema

### Users Table
- `id` (UUID, Primary Key)
- `email` (String, Unique)
- `hashed_password` (String)
- `is_active` (Boolean)
- `is_superuser` (Boolean)
- `is_verified` (Boolean)
- `full_name` (String, Optional)

### Rooms Table
- `id` (Integer, Primary Key)
- `name` (String, Unique)
- `location` (String, Optional)

### Bookings Table
- `id` (Integer, Primary Key)
- `user_id` (UUID, Foreign Key to Users)
- `room_id` (Integer, Foreign Key to Rooms)
- `start_time` (DateTime)
- `end_time` (DateTime)

## Booking Constraints

1. **Duration Limit**: Maximum 4 hours per booking
2. **No Overlaps**: Bookings cannot overlap for the same room
3. **Time Validation**: End time must be after start time
4. **Room Existence**: Room must exist before booking

## Frontend Pages

- `/` - Landing page with login/register links
- `/login` - User login
- `/register` - User registration
- `/dashboard` - User dashboard with navigation
- `/rooms` - View all available rooms
- `/rooms/[id]/book` - Book a specific room
- `/bookings` - View and manage user's bookings

## Admin Features

To create an admin user:
1. Register a new user
2. Run the seed script: `cd backend && python3 seed_data.py`
3. The script creates an admin user with email `admin@example.com` and password `adminpass123`

Admin users can:
- Access `/rooms` endpoint to manage rooms
- View all bookings via `/bookings/all`
- Cancel any booking

## Testing

### Backend Integration Tests
```bash
cd backend
pytest tests/
```

### Manual Testing
1. Start both backend and frontend
2. Register a new user or use admin credentials
3. Navigate to rooms page and book a room
4. Test booking constraints (overlaps, duration limits)
5. View and cancel bookings

## Project Structure

```
toluai-assessment/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app with all endpoints
│   │   ├── auth.py          # Authentication setup
│   │   ├── db.py            # Database configuration
│   │   ├── models.py        # SQLAlchemy models
│   │   └── schemas.py       # Pydantic schemas
│   ├── tests/
│   │   └── test_auth.py     # Integration tests
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile          # Backend container
│   ├── seed_data.py        # Database seeding script
│   └── README.md           # Backend documentation
├── frontend/
│   ├── src/
│   │   ├── app/            # Next.js App Router pages
│   │   ├── components/ui/  # shadcn/ui components
│   │   └── lib/
│   │       ├── api.ts      # API client functions
│   │       └── utils.ts    # Utility functions
│   ├── package.json        # Node.js dependencies
│   ├── Dockerfile         # Frontend container
│   └── README.md          # Frontend documentation
├── docker-compose.yml     # Multi-service deployment
└── README.md             # This file
```

## Environment Variables

### Backend
- `DATABASE_URL` - Database connection string (default: SQLite)
- `SECRET` - JWT secret key (default: development key)

### Frontend
- `NEXT_PUBLIC_API_URL` - Backend API URL (default: http://localhost:8000)

## Development Notes

- The backend uses async SQLAlchemy with SQLite for simplicity
- JWT tokens are used for authentication with 24-hour expiration
- CORS is enabled for development (should be restricted in production)
- The frontend uses shadcn/ui components for consistent styling
- All API calls include proper error handling and user feedback

## Future Enhancements

- Recurring bookings
- Multiple office locations
- Email notifications
- Calendar integration
- Advanced room features (capacity, equipment)
- User roles and permissions
- Booking approval workflows
