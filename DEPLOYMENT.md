# CREA Deployment Guide

This guide provides detailed instructions for deploying the CREA application in different environments.

## Quick Start (Development)

```bash
# Clone repository
git clone <repository-url>
cd CREA_3

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up --build

# In another terminal, seed professional data
docker-compose exec backend python app/scripts/seed_professionals.py
```

Access the application at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs
- MailHog: http://localhost:8025
- Jitsi: https://localhost:8443

## Production Deployment

### Prerequisites

1. **Server Requirements**:
   - Ubuntu 20.04+ or similar Linux distribution
   - 4GB+ RAM
   - 20GB+ disk space
   - Docker and Docker Compose installed
   - Domain name pointed to server

2. **External Services**:
   - SMTP server for email
   - (Optional) Google OAuth credentials
   - SSL certificates (Let's Encrypt recommended)

### Step 1: Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Create application directory
sudo mkdir -p /opt/crea
cd /opt/crea
```

### Step 2: Configure Environment

Create `.env` file with production settings:

```bash
# Application
APP_URL=https://yourdomain.com
FRONTEND_URL=https://yourdomain.com

# Security (CHANGE THESE!)
SECRET_KEY=<generate-strong-random-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database
DATABASE_URL=postgresql://crea_user:STRONG_PASSWORD_HERE@postgres:5432/crea_db

# Redis
REDIS_URL=redis://redis:6379/0

# SMTP (Production email server)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@yourdomain.com

# CORS
CORS_ORIGINS=https://yourdomain.com

# Google OAuth (Optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# External APIs
GAME_THEORY_API_URL=https://game-theory-api.yourdomain.com
CHATBOT_API_URL=https://chatbot-api.yourdomain.com
BLOCKCHAIN_API_URL=https://blockchain-api.yourdomain.com

# Jitsi
JITSI_DOMAIN=meet.yourdomain.com
```

### Step 3: SSL Certificates

#### Option A: Let's Encrypt (Recommended)

```bash
# Install certbot
sudo apt install certbot

# Generate certificates
sudo certbot certonly --standalone -d yourdomain.com -d meet.yourdomain.com

# Certificates will be in /etc/letsencrypt/live/yourdomain.com/
```

#### Option B: Self-Signed (Development/Testing Only)

```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /opt/crea/ssl/key.pem \
  -out /opt/crea/ssl/cert.pem
```

### Step 4: Update Docker Compose for Production

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  postgres:
    restart: always
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      POSTGRES_PASSWORD: STRONG_PASSWORD_HERE

  redis:
    restart: always

  backend:
    restart: always
    env_file: .env
    depends_on:
      - postgres
      - redis

  frontend:
    restart: always
    environment:
      REACT_APP_API_URL: https://yourdomain.com/api

  nginx:
    image: nginx:alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - backend
      - frontend

  jitsi:
    restart: always
    environment:
      - PUBLIC_URL=https://meet.yourdomain.com
    volumes:
      - /etc/letsencrypt/live/meet.yourdomain.com:/config/keys:ro

volumes:
  postgres_data:
```

### Step 5: Nginx Configuration

Create `nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:3000;
    }

    # Redirect HTTP to HTTPS
    server {
        listen 80;
        server_name yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    # Main application
    server {
        listen 443 ssl http2;
        server_name yourdomain.com;

        ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

        # API
        location /api/ {
            proxy_pass http://backend/api/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Frontend
        location / {
            proxy_pass http://frontend/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }

    # Jitsi
    server {
        listen 443 ssl http2;
        server_name meet.yourdomain.com;

        ssl_certificate /etc/letsencrypt/live/meet.yourdomain.com/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/meet.yourdomain.com/privkey.pem;

        location / {
            proxy_pass http://jitsi:443;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
```

### Step 6: Deploy

```bash
# Pull code
git pull origin main

# Build and start services
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Seed professionals data
docker-compose exec backend python app/scripts/seed_professionals.py
```

### Step 7: Post-Deployment

1. **Test the application**:
   - Visit https://yourdomain.com
   - Register a test account
   - Create a test case
   - Verify email delivery

2. **Set up backups**:
```bash
# Database backup script
#!/bin/bash
docker-compose exec -T postgres pg_dump -U crea_user crea_db > backup_$(date +%Y%m%d).sql

# Add to crontab for daily backups
0 2 * * * /opt/crea/backup.sh
```

3. **Set up monitoring**:
   - Configure application monitoring (e.g., Sentry)
   - Set up server monitoring (e.g., Prometheus + Grafana)
   - Configure log aggregation

4. **Security hardening**:
```bash
# Enable firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# Set up fail2ban
sudo apt install fail2ban
```

## Updating the Application

```bash
cd /opt/crea

# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# Check logs
docker-compose logs -f backend frontend
```

## Rollback

```bash
# Stop current version
docker-compose down

# Checkout previous version
git checkout <previous-commit>

# Start previous version
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

## Monitoring and Logs

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend

# Check container status
docker-compose ps

# Check resource usage
docker stats
```

## Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL
docker-compose exec postgres pg_isready -U crea_user

# View database logs
docker-compose logs postgres
```

### Backend Not Starting
```bash
# Check backend logs
docker-compose logs backend

# Verify environment variables
docker-compose exec backend env | grep DATABASE_URL
```

### Frontend Build Errors
```bash
# Rebuild frontend
docker-compose build --no-cache frontend
docker-compose up -d frontend
```

## External API Integration

When integrating with external APIs (game theory, chatbot, blockchain):

1. Ensure API URLs are accessible from the Docker network
2. Configure authentication/API keys in environment variables
3. Test connectivity:
```bash
docker-compose exec backend curl -v https://game-theory-api.yourdomain.com/health
```

## Scaling

For high-traffic deployments:

1. **Database**: Use managed PostgreSQL (AWS RDS, Google Cloud SQL)
2. **Redis**: Use managed Redis (AWS ElastiCache, Redis Cloud)
3. **Application**: Scale backend and frontend services
4. **Load Balancing**: Add Nginx load balancer
5. **CDN**: Use CloudFlare or AWS CloudFront

Example scaling:
```yaml
backend:
  deploy:
    replicas: 3

frontend:
  deploy:
    replicas: 2
```

## Support

For production deployment assistance, contact the development team.
