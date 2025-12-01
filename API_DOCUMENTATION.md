# API Documentation - AI Legal RAG System 2.0

Base URL: `http://localhost:8000/api`

All endpoints require authentication except registration and login. Include JWT token in header:
```
Authorization: Bearer <access_token>
```

## Authentication

### Register
```http
POST /api/auth/register/
Content-Type: application/json

{
  "username": "lawyer123",
  "email": "lawyer@example.com",
  "password": "securepassword",
  "password2": "securepassword",
  "first_name": "John",
  "last_name": "Doe",
  "role": "LAWYER"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "username": "lawyer123",
    "email": "lawyer@example.com",
    "role": "LAWYER"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Login
```http
POST /api/auth/login/
Content-Type: application/json

{
  "username": "lawyer123",
  "password": "securepassword"
}
```

**Response:** Same as register

### Get Current User
```http
GET /api/auth/me/
Authorization: Bearer <token>
```

## Documents

### Upload Document
```http
POST /api/documents/
Content-Type: multipart/form-data
Authorization: Bearer <token>

file: <PDF file>
title: "Case Judgment XYZ vs State" (optional)
```

**Response:**
```json
{
  "id": 1,
  "title": "Case Judgment XYZ vs State",
  "page_count": 25,
  "file_size": 2048576,
  "is_processed": false,
  "uploaded_at": "2024-01-15T10:30:00Z"
}
```

### List Documents
```http
GET /api/documents/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "count": 10,
  "results": [
    {
      "id": 1,
      "title": "Case Judgment",
      "page_count": 25,
      "is_processed": true,
      "chunks_count": 45
    }
  ]
}
```

### Get Document Details
```http
GET /api/documents/{id}/
Authorization: Bearer <token>
```

### Get Document Chunks
```http
GET /api/documents/{id}/chunks/
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": 1,
    "chunk_text": "The court held that...",
    "chunk_index": 0,
    "start_char": 0,
    "end_char": 512
  }
]
```

### Delete Document
```http
DELETE /api/documents/{id}/
Authorization: Bearer <token>
```

## RAG Search

### Query
```http
POST /api/rag/query/
Content-Type: application/json
Authorization: Bearer <token>

{
  "query": "What is the ratio decidendi in XYZ vs State case?",
  "top_k": 5,
  "document_id": 1  // optional: filter by document
}
```

**Response:**
```json
{
  "answer": "The ratio decidendi in XYZ vs State case is...",
  "citations": [
    {
      "chunk_id": 15,
      "document_id": 1,
      "chunk_index": 15,
      "relevance_score": 0.92
    }
  ],
  "retrieved_chunks": [
    {
      "chunk_id": 15,
      "document_id": 1,
      "chunk_index": 15,
      "full_text": "The court held that...",
      "document_title": "XYZ vs State",
      "score": 0.92
    }
  ],
  "query_id": 5
}
```

### Query History
```http
GET /api/rag/history/
Authorization: Bearer <token>
```

### Similar Cases
```http
GET /api/rag/similar-cases/?query=Section 420 IPC&top_k=5
Authorization: Bearer <token>
```

## Drafting

### Generate Draft
```http
POST /api/draft/
Content-Type: application/json
Authorization: Bearer <token>

{
  "draft_type": "NOTICE",
  "context": "Tenant not paying rent for 3 months, property in Mumbai",
  "tone": "ASSERTIVE",
  "language": "English",
  "title": "Legal Notice for Rent Recovery",
  "related_document_ids": [1, 2]  // optional
}
```

**Response:**
```json
{
  "id": 1,
  "draft_type": "NOTICE",
  "title": "Legal Notice for Rent Recovery",
  "content": "To,\n\n[Tenant Name]\n[Address]\n\nSubject: Legal Notice for Recovery of Rent...",
  "tone": "ASSERTIVE",
  "citations": ["Section 106 of Transfer of Property Act"],
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Summarize Document
```http
POST /api/draft/summarize/
Content-Type: application/json
Authorization: Bearer <token>

{
  "document_id": 1,
  "summary_type": "COMPREHENSIVE",  // ISSUE_WISE, ACT_WISE, ARGUMENT_WISE, JUDGMENT_WISE, COMPREHENSIVE
  "save_as_draft": false
}
```

**Response:**
```json
{
  "summary": "Case Summary:\n\nTitle: XYZ vs State\n\nKey Facts:...",
  "summary_type": "COMPREHENSIVE"
}
```

### List Drafts
```http
GET /api/draft/
Authorization: Bearer <token>
```

## Workspace

### Dashboard
```http
GET /api/my/workspace/dashboard/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "recent_documents": [...],
  "recent_drafts": [...],
  "recent_queries": [...],
  "recent_bookmarks": [...],
  "stats": {
    "total_documents": 10,
    "total_drafts": 5,
    "total_queries": 20,
    "total_bookmarks": 8
  }
}
```

### My Drafts
```http
GET /api/my/workspace/my_drafts/
Authorization: Bearer <token>
```

### My Queries
```http
GET /api/my/workspace/my_queries/
Authorization: Bearer <token>
```

### My Bookmarks
```http
GET /api/my/workspace/my_bookmarks/
Authorization: Bearer <token>
```

### Create Bookmark
```http
POST /api/my/bookmarks/
Content-Type: application/json
Authorization: Bearer <token>

{
  "document_id": 1,
  "chunk_id": 15,  // optional
  "note_text": "Important precedent"
}
```

## Admin

### System Statistics
```http
GET /api/admin/stats/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "total_documents": 100,
  "total_chunks": 5000,
  "total_queries": 500,
  "total_bookmarks": 200,
  "processed_documents": 95
}
```

### Vector Database Stats
```http
GET /api/admin/vector-stats/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "collection_name": "legal_documents",
  "points_count": 5000,
  "vectors_count": 5000,
  "indexed_vectors_count": 5000
}
```

### Reindex Documents
```http
POST /api/admin/reindex/
Content-Type: application/json
Authorization: Bearer <token>

{
  "document_ids": [1, 2, 3]  // optional: empty array reindexes all
}
```

## Error Responses

All errors follow this format:
```json
{
  "error": "Error message here"
}
```

**Common Status Codes:**
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Server Error

## Rate Limiting

Currently no rate limiting implemented. For production, consider:
- 100 requests/minute per user
- 10 uploads/hour per user
- 50 queries/hour per user

## Testing with cURL

### Login Example
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "pass"}'
```

### Upload Document
```bash
curl -X POST http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer <token>" \
  -F "file=@document.pdf" \
  -F "title=My Document"
```

### RAG Query
```bash
curl -X POST http://localhost:8000/api/rag/query/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the legal principle?", "top_k": 5}'
```

## Notes

- All timestamps are in ISO 8601 format (UTC)
- File uploads limited to 50MB
- PDF files only for document uploads
- JWT tokens expire after 24 hours (refresh token: 7 days)
- Vector search returns top-k results (default: 5, max: 20)

