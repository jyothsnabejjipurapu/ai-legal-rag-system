# AI Legal RAG System 2.0

A comprehensive Retrieval-Augmented Generation (RAG) system for legal research and document drafting, specifically designed for Indian legal professionals.

## 🎯 Overview

This system transforms legal research from manual, time-consuming processes into AI-powered, efficient workflows. It enables lawyers, students, and legal analysts to quickly search through case judgments, extract legal principles, generate summaries, and draft legal documents.

## ✨ Key Features

### 🔍 Full RAG Pipeline
- Upload legal PDFs with automatic text extraction
- Intelligent chunking and embedding generation
- Semantic search with vector similarity
- AI-generated answers with exact paragraph citations

### 📄 Legal Document Summarization
Generate summaries by:
- **Issue-wise**: Extract and organize all legal issues
- **Act-wise**: Organize by Acts and statutes mentioned
- **Argument-wise**: Extract arguments from both sides
- **Judgment-wise**: Analyze court reasoning and ratio decidendi
- **Comprehensive**: Complete case overview

### ✍️ Legal Drafting Assistant
AI-powered generation of:
- Legal Notices
- Petitions
- Affidavits
- RTI Requests
- Replies and Counter-affidavits
- Contracts
- Legal Opinions
- Case Summaries

### 🌐 Multi-language Support
- English legal language
- Telugu/Hindi query support (with translation)
- Customizable tone (Polite, Assertive, Strict, Formal)

### 🔎 Precedent Finder
- Semantic similarity search for similar cases
- Extract legal principles and sections
- Find relevant Acts and statutes

### 💼 Lawyer Workspace
- Bookmarks and highlights
- Saved searches
- Query history
- Draft management
- Personal notes

## 🏗️ Architecture

```
┌─────────────────┐
│  React Frontend │
└────────┬────────┘
         │
┌────────▼────────┐
│  Django REST API│
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────────┐
│PostgreSQL│ │  Qdrant  │
│ Database │ │  Vector  │
└─────────┘ └──────────┘
```

## 🛠️ Tech Stack

### Backend
- **Django 4.2** + Django REST Framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and Celery broker
- **Celery** - Async task processing
- **Qdrant** - Vector database for embeddings
- **OpenAI GPT-4** - LLM for legal reasoning
- **Sentence Transformers** - Embedding generation

### Frontend
- **React 18** - UI framework
- **Material-UI (MUI)** - Component library
- **Axios** - HTTP client
- **React Router** - Navigation

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Docker (optional, recommended)

### Option 1: Docker (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd Rag-system
```

2. **Set up environment**
```bash
cp backend/.env.example backend/.env
# Edit backend/.env and add your OPENAI_API_KEY
```

3. **Start services**
```bash
docker-compose up -d
```

4. **Run migrations**
```bash
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```

5. **Start Celery worker**
```bash
docker-compose exec celery celery -A legal_rag worker -l info
```

6. **Start frontend**
```bash
cd frontend
npm install
npm start
```

### Option 2: Manual Setup

See [SETUP.md](SETUP.md) for detailed manual setup instructions.

## 📋 Environment Variables

Create `backend/.env` with:

```env
# Django
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=legal_rag_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# OpenAI (Required)
OPENAI_API_KEY=sk-your-key-here

# Qdrant
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=

# Models
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=gpt-4-turbo-preview
```

## 📚 Documentation

- **[SETUP.md](SETUP.md)** - Detailed setup instructions
- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - Complete API reference
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions

## 🗂️ Project Structure

```
Rag-system/
├── backend/
│   ├── legal_rag/          # Django project settings
│   ├── users/              # User authentication
│   ├── documents/          # Document management
│   ├── rag/                # RAG pipeline
│   ├── drafts/             # Legal drafting
│   ├── workspace/          # User workspace
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── contexts/       # React contexts
│   │   └── App.js
│   └── package.json
├── docker-compose.yml
└── README.md
```

## 🔧 Development

### Running Tests
```bash
cd backend
python manage.py test
```

### Creating Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

## 🚢 Deployment

1. Set `DEBUG=False` in `.env`
2. Configure `ALLOWED_HOSTS`
3. Set up static file serving (WhiteNoise or Nginx)
4. Use production database
5. Configure Redis for production
6. Set up Qdrant cluster or use Qdrant Cloud
7. Configure S3 for file storage
8. Use Gunicorn + Nginx

```bash
# Production server
gunicorn legal_rag.wsgi:application --bind 0.0.0.0:8000
```

## 🐛 Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for detailed troubleshooting guide.

Common issues:
- **500 Internal Server Error**: Run migrations (`python manage.py migrate`)
- **Database Connection Error**: Check PostgreSQL is running and credentials
- **Document Processing Fails**: Ensure Celery worker is running

## 📝 License

[Your License Here]

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues first
- Provide detailed error messages

---

**Built with ❤️ for the Indian legal community**
