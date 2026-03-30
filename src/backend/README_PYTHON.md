# Python Backend for Phishing Simulation Platform

The backend has been converted from TypeScript/Node.js to Python/FastAPI.

## Setup

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Create environment file:**
Copy `.env.example` to `.env` and update with your configuration:
```bash
cp .env.example .env
```
⚠️ **IMPORTANT**: Never commit the `.env` file to version control. It contains sensitive credentials.

3. **Configure Environment Variables:**
Edit `.env` with your settings:
- `JWT_SECRET` - Change to a strong random string for production
- `SMTP_USER` & `SMTP_PASS` - Configure with your email service
- For Gmail: Use [App Passwords](https://myaccount.google.com/apppasswords)

4. **Initialize database:**
```bash
python seed.py
```

## Running the Backend

**Development mode (with auto-reload):**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 3001
```

**Production mode:**
```bash
uvicorn main:app --host 0.0.0.0 --port 3001 --workers 4
```

The server will start on `http://localhost:3001`

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login user
- `POST /api/auth/register` - Register new user  
- `GET /api/auth/me` - Get current user info

### Campaigns
- `GET /api/campaigns` - List all campaigns
- `GET /api/campaigns/{id}` - Get campaign details
- `POST /api/campaigns` - Create campaign
- `PUT /api/campaigns/{id}/status` - Update campaign status
- `DELETE /api/campaigns/{id}` - Delete campaign

### Templates
- `GET /api/templates` - List all templates
- `POST /api/templates` - Create template

### Tracking
- `GET /api/tracking/pixel/{campaign_id}/{email}` - Track email open
- `GET /api/tracking/click/{campaign_id}/{email}` - Track link click

### Health
- `GET /health` - Health check

## Demo Credentials

After running `seed.py`:
- **Admin**: admin@phishsim.local / admin123
- **Manager**: manager@phishsim.local / manager123
- **User**: user@phishsim.local / user123

## Directory Structure

```
src/backend/
├── main.py                  # FastAPI application
├── config.py               # Configuration settings
├── database.py             # SQLAlchemy models & setup
├── schemas.py              # Pydantic schemas for validation
├── auth_service.py         # Authentication logic
├── campaign_service.py     # Campaign business logic
├── email_service.py        # Email sending
├── tracking_service.py     # Event tracking
├── seed.py                 # Database seeding script
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
└── .env.example           # Example environment file
```

## Database

SQLite database is stored at `data/phishsim.db` (configurable via `.env`)

## Dependencies

- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **SQLAlchemy** - ORM
- **Pydantic** - Data validation
- **PyJWT** - JWT tokens
- **bcrypt** - Password hashing
- **python-dotenv** - Environment configuration

## Security Notes

⚠️ **Important Security Checklist:**

- ✅ `.env` file is listed in `.gitignore` and should NEVER be committed
- ✅ Use `.env.example` as a template for configuration
- ✅ Set a strong, unique `JWT_SECRET` in production
- ✅ Use environment variables for all sensitive data
- ✅ Enable HTTPS in production
- ✅ Use app-specific passwords for SMTP (not main account password)
- ✅ Regularly update dependencies: `pip install --upgrade -r requirements.txt`

## Deployment

### Production Server Setup

For production, use a process manager and ASGI server:

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn main:app \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:3001 \
  --access-logfile - \
  --error-logfile -
```

### Environment Variables for Production

Set these via your deployment platform:

```bash
export JWT_SECRET="generate-a-strong-random-key"
export SMTP_USER="your-email@gmail.com"
export SMTP_PASS="your-app-password"
export DB_PATH="/var/lib/phishsim/phishsim.db"
```

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=3001
EXPOSE $PORT

CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:3001"]
```

Build and run:

```bash
docker build -t phishing-sim-backend .
docker run -p 3001:3001 \
  -e JWT_SECRET="your-secret" \
  -e SMTP_USER="your-email" \
  -e SMTP_PASS="your-password" \
  phishing-sim-backend
```

### Cloud Platforms

- **Heroku, Railway, Render**: Deploy Python apps directly from GitHub
- **AWS**: EC2, Elastic Beanstalk, or Lambda
- **Azure**: App Service or Container Instances
- **DigitalOcean**: App Platform or Droplets

For any platform, ensure environment variables are set securely.

## Troubleshooting

**Port 3001 already in use?**
```bash
# Find and kill process
lsof -ti:3001 | xargs kill -9
```

**SMTP connection failed?**
- Verify credentials in `.env`
- Check firewall allows outbound SMTP
- For Gmail: enable [App Passwords](https://myaccount.google.com/apppasswords)
- Test SMTP: `python -c "import smtplib; ..."`

**Database locked?**
- Delete `data/phishsim.db` and rerun `python seed.py`
- Ensure only one instance is running
