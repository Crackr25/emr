# EMR Backend - HIPAA-Compliant Electronic Medical Records System

A secure, HIPAA-compliant EMR backend built with FastAPI and PostgreSQL.

## Setup Instructions

### 1. Create Virtual Environment

```bash
# Navigate to the backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Or for Windows Command Prompt
.\venv\Scripts\activate.bat
```

### 2. Install Dependencies

```bash
# Make sure you're in the backend directory with venv activated
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and update with your actual values
```

### 4. Start PostgreSQL Database

```bash
# Navigate back to the root directory
cd ..

# Start Docker container
docker-compose up -d

# Check if the container is running
docker-compose ps

# View logs
docker-compose logs -f postgres
```

### 5. Stop the Database

```bash
docker-compose down

# To remove volumes as well (WARNING: This deletes all data)
docker-compose down -v
```

## Project Structure

```
emr/
├── backend/
│   ├── requirements.txt
│   └── venv/
├── docker-compose.yml
├── .env.example
├── .env (create from .env.example)
├── .gitignore
└── README.md
```

## Security Notes

- Never commit `.env` file to version control
- Change default passwords in production
- Use strong, randomly generated SECRET_KEY
- Enable SSL/TLS for database connections in production
- Implement proper audit logging for HIPAA compliance
- Encrypt PHI (Protected Health Information) at rest and in transit

## Next Steps

1. Create FastAPI application structure
2. Implement database models with SQLAlchemy
3. Set up authentication and authorization
4. Implement audit logging
5. Add encryption for sensitive data
6. Configure CORS and security headers
