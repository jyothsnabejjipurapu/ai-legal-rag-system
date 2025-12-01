# Setup Guide

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis
- Qdrant
- OpenAI API Key

## Installation Steps

### 1. Clone Repository
```bash
git clone <repository-url>
cd Rag-system
```

### 2. Backend Setup

#### Using Docker (Recommended)
```bash
# Copy environment file
cp backend/.env.example backend/.env

# Edit backend/.env and add:
# - OPENAI_API_KEY
# - Database credentials
# - Other settings

# Start services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser

# Start Celery
docker-compose exec celery celery -A legal_rag worker -l info
```

#### Manual Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env file

# Set up database
createdb legal_rag_db  # Or use psql

# Run migrations
python manage.py migrate
python manage.py createsuperuser

# Start server
python manage.py runserver
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### 4. Start Additional Services

#### Redis
```bash
# Using Docker
docker run -d -p 6379:6379 redis:7-alpine

# Or install locally
redis-server
```

#### Qdrant
```bash
# Using Docker
docker run -d -p 6333:6333 -p 6334:6334 qdrant/qdrant:latest

# Or download from https://qdrant.tech/documentation/guides/installation/
```

#### Celery Worker
```bash
cd backend
celery -A legal_rag worker -l info
```

## Verification

1. **Backend**: http://localhost:8000/api/auth/login/
2. **Frontend**: http://localhost:3000
3. **Qdrant Dashboard**: http://localhost:6333/dashboard
4. **Admin Panel**: http://localhost:8000/admin/

## First Steps

1. Register/Login at http://localhost:3000
2. Upload a PDF document
3. Wait for processing (1-2 minutes)
4. Try RAG search with a legal question
5. Generate a legal draft

## Environment Variables

Required variables in `backend/.env`:

```env
SECRET_KEY=your-secret-key
OPENAI_API_KEY=sk-your-key-here
DB_NAME=legal_rag_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
QDRANT_URL=http://localhost:6333
```

## Troubleshooting

### Database Connection Error
- Ensure PostgreSQL is running
- Check credentials in `.env`
- Verify database exists

### Redis Connection Error
- Ensure Redis is running
- Check `CELERY_BROKER_URL` in `.env`

### Qdrant Connection Error
- Ensure Qdrant is running
- Check `QDRANT_URL` in `.env`
- Verify port 6333 is accessible

### OpenAI API Error
- Verify API key is correct
- Check API quota/credits
- Ensure model name is valid

For more help, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
