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



## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Almavj/Phishism.git
cd phishism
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
- **JWT_SECRET** - Secret key for JWT tokens 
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



**⚠️ Legal Notice**: This tool is designed for authorized security awareness training only. Unauthorized use may violate laws. Always obtain proper authorization before conducting phishing simulations.
