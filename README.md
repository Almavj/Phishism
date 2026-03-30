# Phishing Simulation and Security Awareness Platform

A comprehensive phishing simulation platform for security awareness training. Users can create phishing campaigns, track email opens and link clicks, and provide security training to employees.

## Features

- 🎯 Create and manage phishing simulation campaigns
- 📧 Send templated phishing emails
- 📊 Track email opens and link clicks in real-time
- 📚 Security awareness training modules
- 👥 User and role management (Admin, Manager, User)
- 🔐 JWT-based authentication
- 📱 Responsive web interface

## Tech Stack

### Frontend
- React with TypeScript
- Vite
- TailwindCSS

### Backend
- Python 3.x
- FastAPI
- SQLAlchemy ORM
- SQLite Database
- JWT Authentication

## Project Structure

```
phishing/
├── src/
│   ├── backend/          # Python FastAPI backend
│   ├── frontend/         # React TypeScript frontend
│   └── shared/          # Shared types and utilities
├── package.json         # Root workspace configuration
└── README.md           # This file
```

## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/phishing-sim.git
cd phishing-sim
```

### 2. Backend Setup

```bash
# Install Python dependencies
cd src/backend
pip install -r requirements.txt

# Create environment file from template
cp .env.example .env

# Edit .env with your configuration (especially SMTP credentials)
nano .env
```

### 3. Frontend Setup

```bash
# Install Node dependencies
cd src/frontend
npm install
```

### 4. Initialize Database

```bash
# From src/backend directory
python seed.py
```

This creates the SQLite database and seeds it with demo users.

## Running the Application

### Development Mode

```bash
# From root directory - runs both backend and frontend
npm run dev

# Or run separately:
# Backend (from src/backend)
uvicorn main:app --reload --host 0.0.0.0 --port 3001

# Frontend (from src/frontend)
npm run dev
```

### Production Build

```bash
# From root directory
npm run build

# Run backend in production
cd src/backend
uvicorn main:app --host 0.0.0.0 --port 3001 --workers 4
```

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

- **PORT** - Backend server port (default: 3001)
- **DB_PATH** - SQLite database location
- **JWT_SECRET** - Secret key for JWT tokens (⚠️ Change in production)
- **SMTP_HOST** - Email server hostname
- **SMTP_PORT** - Email server port
- **SMTP_SECURE** - Use TLS (true/false)
- **SMTP_USER** - Email account username
- **SMTP_PASS** - Email account password or app password

### Gmail SMTP Setup

1. Enable 2-Factor Authentication on your Google Account
2. Go to https://myaccount.google.com/apppasswords
3. Generate an app password for "Mail" and "Windows Computer"
4. Use the 16-character password as `SMTP_PASS` in `.env`

## Demo Credentials

After running `seed.py`, use these credentials:

| Role    | Email                      | Password |
|---------|----------------------------|----------|
| Admin   | admin@phishsim.local      | admin123 |
| Manager | manager@phishsim.local    | manager123 |
| User    | user@phishsim.local       | user123  |

## Backend API Documentation

Full API documentation available at `http://localhost:3001/docs` when running in development mode.

### Key Endpoints

- **Authentication**: `POST /api/auth/login`, `POST /api/auth/register`, `GET /api/auth/me`
- **Campaigns**: `GET /api/campaigns`, `POST /api/campaigns`, `PUT /api/campaigns/{id}/status`
- **Templates**: `GET /api/templates`, `POST /api/templates`
- **Tracking**: `GET /api/tracking/pixel/{campaign_id}/{email}`, `GET /api/tracking/click/{campaign_id}/{email}`
- **Health**: `GET /health`

See [Backend README](src/backend/README_PYTHON.md) for full API details.

## Security Considerations

⚠️ **Important Security Notes:**

- Never commit `.env` files with real credentials to version control
- Always use strong, unique `JWT_SECRET` in production
- Store credentials in environment variables or secure secret management systems
- Use HTTPS in production
- Regularly update dependencies for security patches
- Change demo credentials in production environments
- Use app-specific passwords (not your main password) for SMTP

## Deployment

### Docker (Optional)

Create a `Dockerfile` for the backend and `docker-compose.yml` to orchestrate both services.

### Cloud Platforms

#### Heroku
```bash
# Install Heroku CLI
# Login
heroku login

# Create app
heroku create your-app-name

# Add buildpacks
heroku buildpacks:add heroku/python
heroku buildpacks:add heroku/nodejs

# Set environment variables
heroku config:set JWT_SECRET=your-secret
heroku config:set SMTP_USER=your-email
heroku config:set SMTP_PASS=your-password

# Deploy
git push heroku main
```

#### AWS, Azure, DigitalOcean
Follow platform-specific guides for Python FastAPI and React deployments.

### Local Production

```bash
# Install gunicorn for production ASGI server
pip install gunicorn

# Run backend with gunicorn
cd src/backend
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3001

# Build and serve frontend (use nginx in production)
cd src/frontend
npm run build
# Serve dist/ directory with nginx
```

## Development

### Run Tests

```bash
npm run test
```

### Code Linting

```bash
npm run lint
```

### Backend Development

See [Backend README](src/backend/README_PYTHON.md) for detailed backend documentation.

## Troubleshooting

### SMTP Connection Issues
- Verify SMTP credentials in `.env`
- Check firewall/network access to SMTP server
- Enable "Less secure app access" for Gmail (or use app passwords)
- Test with: `python -m smtplib`

### Database Issues
- Delete `.db` file and run `seed.py` again
- Check `DB_PATH` is writable
- Ensure `data/` directory exists

### Port Already in Use
- Change `PORT` in `.env`
- Or kill existing process: `lsof -ti:3001 | xargs kill -9`

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues and questions, please open an issue on GitHub.

---

**⚠️ Legal Notice**: This tool is designed for authorized security awareness training only. Unauthorized use may violate laws. Always obtain proper authorization before conducting phishing simulations.
