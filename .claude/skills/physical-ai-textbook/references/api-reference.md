# API Reference

## Backend API (FastAPI — port 8000)

### POST /api/v1/chat
Non-streaming RAG chat. **Note:** Chat endpoints will change when ChatKit SDK is integrated (required per hackathon rules).

**Request:**
```json
{
  "message": "What is ROS 2?",
  "selected_text": "",
  "chapter": ""
}
```

**Response:**
```json
{
  "response": "ROS 2 (Robot Operating System 2) is a middleware framework...",
  "sources": []
}
```

**Notes:**
- `selected_text`: If user selected text on the page, it's included for context
- `chapter`: Optional filter to restrict search to a specific chapter
- Uses `rag_agent` with `search_book` function tool

---

### POST /api/v1/chat/stream
SSE streaming chat (same request body as `/chat`).

**Event stream:**
```
event: message
data: {"content": "chunk of text..."}

event: done
data: {"finished": true}
```

---

### POST /api/v1/personalize
Adapt chapter content based on user background.

**Request:**
```json
{
  "chapter_content": "The chapter text (max ~4000 chars)...",
  "software_background": "beginner",
  "hardware_background": "intermediate"
}
```

**Response:**
```json
{
  "personalized_content": "Adapted chapter text..."
}
```

**Background values:** `beginner`, `intermediate`, `advanced`

---

### POST /api/v1/translate
Translate chapter content to Urdu.

**Request:**
```json
{
  "chapter_content": "The chapter text (max ~4000 chars)..."
}
```

**Response:**
```json
{
  "translated_content": "اردو ترجمہ..."
}
```

**Translation rules:** Technical terms stay English, code blocks untouched, markdown preserved.

---

### GET /
Health/info endpoint.
```json
{"message": "Physical AI Textbook API", "version": "1.0.0"}
```

### GET /health
```json
{"status": "healthy"}
```

---

## Auth API (Express — port 3001)

### POST /api/auth/signup

**Request:**
```json
{
  "email": "user@example.com",
  "password": "min6chars",
  "name": "User Name",
  "software_background": "intermediate",
  "hardware_background": "beginner"
}
```

**Response (201):**
```json
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "User Name",
    "software_background": "intermediate",
    "hardware_background": "beginner"
  },
  "token": "hex-string-64-chars"
}
```

**Errors:** 400 (missing fields), 409 (email exists), 500 (server error)

---

### POST /api/auth/signin

**Request:**
```json
{
  "email": "user@example.com",
  "password": "min6chars"
}
```

**Response (200):** Same as signup response.

**Errors:** 400 (missing fields), 401 (invalid credentials)

---

### GET /api/auth/session

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "User Name",
    "software_background": "intermediate",
    "hardware_background": "beginner"
  }
}
```

**Errors:** 401 (no token, invalid, or expired)

---

### POST /api/auth/signout

**Headers:** `Authorization: Bearer <token>`

**Response:** `{"success": true}`

Deletes the session from the database.
