# Troubleshooting Guide

## Fixed Issues

### 1. React Router Warnings ✅
- Added future flags to Router component to suppress v7 warnings
- These are just warnings and don't affect functionality

### 2. Registration 400 Error ✅
- Improved error handling in registration endpoint
- Better error message extraction from Django validation errors
- Frontend now displays detailed validation errors

### 3. 500 Internal Server Errors ✅
Fixed several potential causes:

#### a) Document Serializer Issues
- Changed `chunks_count` from `source='chunks.count'` to `SerializerMethodField` with safe access
- Added error handling for PDF URL generation

#### b) File Storage Issues
- Added support for cloud storage (S3) by handling `NotImplementedError` when using `default_storage.path()`
- Falls back to temporary file creation for cloud storage

#### c) Error Handling
- Added try-catch blocks in all view methods
- Added logging for debugging
- Views now return proper error responses instead of crashing

#### d) Chunk Index Calculation
- Fixed inefficient `len(document.chunks.all())` call in loop
- Now uses incremental `chunk_index` counter

## Common Issues and Solutions

### Database Not Migrated
**Error**: `relation "users_user" does not exist` or similar

**Solution**:
```bash
cd backend
python manage.py migrate
```

### Missing Environment Variables
**Error**: Connection errors or API failures

**Solution**: Ensure `.env` file exists with:
```env
OPENAI_API_KEY=your-key
SECRET_KEY=your-secret
DB_NAME=legal_rag_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
```

### Celery Not Running
**Error**: Documents not processing embeddings

**Solution**:
```bash
# In backend directory
celery -A legal_rag worker -l info
```

### Qdrant Not Running
**Error**: Vector search failures

**Solution**:
```bash
# Using Docker
docker run -d -p 6333:6333 qdrant/qdrant:latest

# Or check if already running
docker ps | grep qdrant
```

### CORS Errors
**Error**: Frontend can't connect to backend

**Solution**: Check `CORS_ALLOWED_ORIGINS` in `settings.py` includes your frontend URL

### Media Files Not Accessible
**Error**: PDFs not loading

**Solution**: 
1. Ensure `MEDIA_ROOT` directory exists
2. Check file permissions
3. In development, ensure `DEBUG=True` and static/media URLs are configured

## Debugging Steps

### 1. Check Backend Logs
```bash
# If using Docker
docker-compose logs backend

# If running directly
# Check console output or logs
```

### 2. Check Database Connection
```bash
python manage.py dbshell
# Should connect to PostgreSQL
```

### 3. Test API Endpoints
```bash
# Test authentication
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "test"}'

# Test documents (requires auth token)
curl -X GET http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer <token>"
```

### 4. Check Frontend Console
- Open browser DevTools (F12)
- Check Console tab for errors
- Check Network tab for failed requests

### 5. Enable Django Debug
In `settings.py`, ensure:
```python
DEBUG = True
```

Then check Django error pages for detailed tracebacks.

## Common Error Messages

### "Internal Server Error" (500)
- Check backend logs
- Verify database migrations
- Check all services are running (PostgreSQL, Redis, Qdrant)

### "Bad Request" (400)
- Check request format
- Verify required fields are provided
- Check validation errors in response

### "Unauthorized" (401)
- Check JWT token is valid
- Verify token is included in Authorization header
- Token may have expired - try logging in again

### "Not Found" (404)
- Check URL path is correct
- Verify resource exists
- Check URL routing in `urls.py`

## Still Having Issues?

1. **Check all services are running**:
   - PostgreSQL
   - Redis
   - Qdrant
   - Django backend
   - Celery worker

2. **Verify environment variables**:
   ```bash
   # In backend directory
   python manage.py shell
   >>> from django.conf import settings
   >>> print(settings.OPENAI_API_KEY[:10])  # Should show first 10 chars
   ```

3. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Check database**:
   ```bash
   python manage.py dbshell
   \dt  # List tables
   ```

5. **Test individual components**:
   - Test database: `python manage.py test`
   - Test API: Use Postman or curl
   - Test frontend: Check browser console

## Getting Help

If issues persist:
1. Check backend logs for detailed error messages
2. Check browser console for frontend errors
3. Verify all dependencies are installed
4. Ensure all services are running
5. Check network connectivity between services

