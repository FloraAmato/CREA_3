# CREA - Fair Division Web Application

CREA is a comprehensive web application designed to support fair division of goods in situations such as inheritance or separation, using game-theory-based algorithms and legal guidance tools.

## Features

### Core Functionality
- **User Management**: Registration, login, profile management with OAuth support (Google)
- **Case Management**: Create and manage dispute cases for inheritance, separation, or divorce
- **Asset Management**: Define divisible and indivisible assets with estimated values
- **Preference Expression**: Two methods for parties to express preferences:
  - Point Allocation: Distribute a fixed budget of points across assets
  - Rating Scale: Rate each asset on a configurable scale
- **Fair Division Algorithm**: Integration with external game theory API for computing fair allocations
- **Video Meetings**: Self-hosted Jitsi integration for parties to communicate
- **Professional Directory**: Search for nearby lawyers and mediators
- **Notifications**: In-app and email notifications for case updates
- **Invitations**: Secure invitation system for adding parties to cases

### Accessibility Features
- **High Contrast Mode**: Enhanced visibility for users with low vision
- **Adjustable Text Size**: Four size options (small, medium, large, extra-large)
- **Dyslexia-Friendly Mode**: Optimized font and spacing
- **Screen Reader Support**: Full ARIA labels and semantic HTML
- **Keyboard Navigation**: Complete keyboard accessibility

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL 15
- **Cache/Sessions**: Redis 7
- **Authentication**: JWT tokens with OAuth2 support
- **Email**: SMTP (MailHog for development)
- **ORM**: SQLAlchemy

### Frontend
- **Framework**: React 18 with TypeScript
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Styling**: Custom CSS with accessibility features

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Video Conferencing**: Jitsi Meet (self-hosted)
- **Email Testing**: MailHog

## Architecture

```
CREA_3/
├── backend/
│   ├── app/
│   │   ├── core/          # Configuration, database, security
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── routers/       # API endpoints
│   │   └── services/      # Business logic
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── contexts/      # React contexts (Auth, Accessibility)
│   │   ├── pages/         # Page components
│   │   └── services/      # API client
│   ├── Dockerfile
│   └── package.json
└── docker-compose.yml
```

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Git

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd CREA_3
```

2. Create environment file:
```bash
cp .env.example .env
```

3. (Optional) Configure environment variables in `.env`:
   - Google OAuth credentials
   - External API URLs (game theory, chatbot, blockchain)

4. Start the application:
```bash
docker-compose up --build
```

5. Access the application:
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/docs
   - **MailHog (Email testing)**: http://localhost:8025
   - **Jitsi**: https://localhost:8443

### First-Time Setup

1. Register a new account at http://localhost:3000/register
2. Create a new case
3. Add assets to the case
4. Invite other parties via email
5. Express preferences over assets
6. Compute fair allocation (requires game theory API)

## API Documentation

The backend provides a comprehensive REST API. Full documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Main API Endpoints

#### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login with credentials
- `POST /api/auth/google` - Login with Google OAuth

#### Cases
- `GET /api/cases/` - List user's cases
- `POST /api/cases/` - Create new case
- `GET /api/cases/{id}` - Get case details
- `PUT /api/cases/{id}` - Update case
- `POST /api/cases/{id}/compute-allocation` - Compute fair allocation

#### Assets
- `GET /api/assets/case/{case_id}` - List case assets
- `POST /api/assets/` - Create asset
- `PUT /api/assets/{id}` - Update asset

#### Preferences
- `GET /api/preferences/case/{case_id}/my-preferences` - Get user's preferences
- `POST /api/preferences/case/{case_id}/submit` - Submit preferences

#### Video Meetings
- `GET /api/meetings/case/{case_id}` - List case meetings
- `POST /api/meetings/` - Create meeting
- `POST /api/meetings/{id}/join` - Join meeting

## External API Integration

CREA integrates with three external REST APIs:

### 1. Game Theory API
**Endpoint**: Configured via `GAME_THEORY_API_URL`

**Purpose**: Computes fair allocations based on party preferences

**Request Format**:
```json
{
  "case_id": 1,
  "preference_method": "point_allocation",
  "point_budget": 100,
  "assets": [
    {"id": 1, "name": "House", "is_divisible": false, "estimated_value": 300000}
  ],
  "parties": [
    {"party_id": 1, "preferences": {1: 50, 2: 30, 3: 20}}
  ]
}
```

**Response Format**:
```json
{
  "allocation_result": "{...}",
  "fairness_metrics": "{...}",
  "allocations": {...},
  "compensations": {...}
}
```

### 2. Chatbot API
**Endpoint**: Configured via `CHATBOT_API_URL`

**Purpose**: Provides legal guidance and similar case information

**Request Format**:
```json
{
  "question": "What are the inheritance laws in Italy?",
  "context": {
    "country": "IT",
    "case_type": "inheritance"
  }
}
```

### 3. Blockchain API (Future)
**Endpoint**: Configured via `BLOCKCHAIN_API_URL`

**Purpose**: Records anonymized case outcomes on blockchain

## Database Schema

### Main Tables
- **users**: User accounts and authentication
- **cases**: Dispute cases
- **assets**: Items to be divided
- **parties**: Users participating in cases
- **preferences**: User preferences for assets
- **invitations**: Case invitations
- **professionals**: Directory of lawyers/mediators
- **video_meetings**: Scheduled video calls
- **notifications**: User notifications

## Development

### Backend Development

1. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Run backend locally:
```bash
uvicorn app.main:app --reload
```

### Frontend Development

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Run frontend locally:
```bash
npm start
```

### Adding Sample Data

To populate the professionals directory with sample data:

```bash
docker-compose exec backend python -c "from app.scripts.seed_professionals import seed; seed()"
```

## Security Considerations

- All passwords are hashed using bcrypt
- JWT tokens for authentication
- CORS configured for allowed origins
- SQL injection protection via SQLAlchemy ORM
- Input validation using Pydantic
- Secure video meeting rooms with unique identifiers
- Email verification (configurable)
- Session management with Redis

## Accessibility Compliance

CREA is designed to meet WCAG 2.1 Level AA standards:

- ✅ Semantic HTML throughout
- ✅ ARIA labels for interactive elements
- ✅ Keyboard navigation support
- ✅ High contrast mode
- ✅ Adjustable text sizes
- ✅ Dyslexia-friendly font option
- ✅ Focus indicators
- ✅ Skip navigation links
- ✅ Alt text for images
- ✅ Screen reader compatible

## Troubleshooting

### Common Issues

**Backend won't start**:
- Check PostgreSQL is running: `docker-compose ps postgres`
- Check logs: `docker-compose logs backend`
- Verify environment variables in `.env`

**Frontend can't connect to backend**:
- Ensure `REACT_APP_API_URL` is set correctly
- Check CORS settings in backend configuration
- Verify backend is running on port 8000

**Jitsi meetings not working**:
- Accept the self-signed certificate at https://localhost:8443
- Check Jitsi container is running: `docker-compose ps jitsi`

**Database migrations**:
```bash
docker-compose exec backend alembic upgrade head
```

## Production Deployment

### Before Deploying to Production

1. **Change Secret Key**: Update `SECRET_KEY` in environment variables
2. **Configure Email**: Set up proper SMTP server
3. **Enable HTTPS**: Configure SSL certificates
4. **Set Strong Passwords**: Update all default passwords
5. **Configure OAuth**: Add production OAuth credentials
6. **Database Backups**: Set up regular PostgreSQL backups
7. **Email Verification**: Enable email verification for new users
8. **Rate Limiting**: Implement API rate limiting
9. **Monitoring**: Set up application monitoring
10. **External APIs**: Configure production URLs for game theory, chatbot, blockchain APIs

### Environment Variables for Production

```bash
SECRET_KEY=<strong-random-secret>
DATABASE_URL=postgresql://user:pass@db:5432/crea_prod
CORS_ORIGINS=https://yourdomain.com
SMTP_HOST=smtp.yourprovider.com
SMTP_PORT=587
SMTP_USER=your-email@domain.com
SMTP_PASSWORD=<your-smtp-password>
GOOGLE_CLIENT_ID=<production-client-id>
GOOGLE_CLIENT_SECRET=<production-client-secret>
GAME_THEORY_API_URL=https://game-theory-api.yourdomain.com
CHATBOT_API_URL=https://chatbot-api.yourdomain.com
BLOCKCHAIN_API_URL=https://blockchain-api.yourdomain.com
```

## Contributing

This project was developed as part of the CREA EU initiative for fair asset division.

## License

[Specify license]

## Support

For issues or questions:
- Create an issue in the repository
- Contact the development team

## Acknowledgments

- Game theory algorithms provided by [Team Name]
- Chatbot powered by [Team Name]
- Blockchain integration by [Team Name]
- Built with support from the European Union

---

**Version**: 1.0.0
**Last Updated**: 2025-11-21
