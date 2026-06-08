# Judge0 RapidAPI Setup & Troubleshooting Guide

## 📋 Table of Contents
1. [Why You Get 403 Forbidden](#why-403-forbidden)
2. [Setup Instructions](#setup-instructions)
3. [Testing with curl](#testing-with-curl)
4. [Testing with Postman](#testing-with-postman)
5. [Debug Checklist](#debug-checklist)
6. [API Response Examples](#api-response-examples)

---

## Why 403 Forbidden?

The 403 error means **authentication failed**. Common causes:

| Issue | Solution |
|-------|----------|
| Invalid/placeholder API key | Get real key from RapidAPI |
| Wrong API host header | Must be exactly `judge0-ce.p.rapidapi.com` |
| Headers not matching RapidAPI format | Use lowercase: `x-rapidapi-key`, `x-rapidapi-host` |
| API key has leading/trailing spaces | Trim whitespace in .env |
| RapidAPI subscription expired/inactive | Check RapidAPI dashboard |

---

## Setup Instructions

### Step 1: Get Your RapidAPI Credentials

1. Go to https://rapidapi.com/judge0-official/api/judge0-ce
2. Click **"Subscribe"** (free tier available)
3. After subscription, go to **API endpoints** tab
4. You'll see your **API Key** at the top
5. Copy it (looks like: `abcdef123456...`)

### Step 2: Update Your .env File

```bash
# Replace the placeholder with your actual API key
JUDGE0_API_KEY=your-actual-api-key-from-rapidapi
JUDGE0_API_HOST=judge0-ce.p.rapidapi.com
JUDGE0_API_URL=https://judge0-ce.p.rapidapi.com
```

**⚠️ Important:**
- No spaces before or after the key
- Keep it private (don't commit to git)
- Add `.env` to `.gitignore`

### Step 3: Verify Django Loads .env

The updated `settings.py` now includes logging. Run Django in debug mode:

```bash
python manage.py runserver
```

Check console for messages like:
```
INFO: JUDGE0_API_KEY loaded successfully
INFO: Using Judge0 host: judge0-ce.p.rapidapi.com
```

---

## Testing with curl

### Test 1: Simple Python Submission (Wait Mode)

```bash
curl -X POST "https://judge0-ce.p.rapidapi.com/submissions?base64_encoded=false&wait=true" \
  -H "content-type: application/json" \
  -H "x-rapidapi-key: YOUR_API_KEY_HERE" \
  -H "x-rapidapi-host: judge0-ce.p.rapidapi.com" \
  -d '{
    "language_id": 71,
    "source_code": "print(\"Hello, World!\")"
  }'
```

**Expected Response (wait=true):**
```json
{
  "stdout": "Hello, World!\n",
  "time": "0.128",
  "memory": 11392,
  "stderr": null,
  "token": "abc123xyz",
  "compile_output": null,
  "message": null,
  "status": {
    "id": 3,
    "description": "Accepted"
  }
}
```

### Test 2: No-Wait Mode (Like Your App)

**Submit code:**
```bash
curl -X POST "https://judge0-ce.p.rapidapi.com/submissions?base64_encoded=false&wait=false" \
  -H "content-type: application/json" \
  -H "x-rapidapi-key: YOUR_API_KEY_HERE" \
  -H "x-rapidapi-host: judge0-ce.p.rapidapi.com" \
  -d '{
    "language_id": 71,
    "source_code": "print(123 + 456)"
  }'
```

**Response (will have only token):**
```json
{
  "token": "abc123xyz"
}
```

**Get result (use the token from above):**
```bash
curl -X GET "https://judge0-ce.p.rapidapi.com/submissions/abc123xyz?base64_encoded=false" \
  -H "x-rapidapi-key: YOUR_API_KEY_HERE" \
  -H "x-rapidapi-host: judge0-ce.p.rapidapi.com"
```

**Response:**
```json
{
  "stdout": "579\n",
  "time": "0.123",
  "memory": 9876,
  "stderr": null,
  "token": "abc123xyz",
  "compile_output": null,
  "message": null,
  "status": {
    "id": 3,
    "description": "Accepted"
  }
}
```

### Test 3: Verify API Key is Working

This will fail if your key is wrong:
```bash
curl -X GET "https://judge0-ce.p.rapidapi.com/languages" \
  -H "x-rapidapi-key: YOUR_API_KEY_HERE" \
  -H "x-rapidapi-host: judge0-ce.p.rapidapi.com"
```

If you get 403, your API key is invalid.

---

## Testing with Postman

### Import Collection

1. Open Postman
2. Create a new **Request**
3. Set to **POST** method
4. URL: `https://judge0-ce.p.rapidapi.com/submissions?base64_encoded=false&wait=false`

### Headers Tab

| Key | Value |
|-----|-------|
| `content-type` | `application/json` |
| `x-rapidapi-key` | `your-api-key-here` |
| `x-rapidapi-host` | `judge0-ce.p.rapidapi.com` |

### Body Tab

1. Select **raw**
2. Select **JSON**
3. Paste:

```json
{
  "language_id": 71,
  "source_code": "x = 10\ny = 20\nprint(x + y)"
}
```

### Click Send

You should get a response with a `token`. Copy it.

### Create Second Request to Get Result

1. New **GET** request
2. URL: `https://judge0-ce.p.rapidapi.com/submissions/{token}?base64_encoded=false`
3. Same headers
4. Send

---

## Language IDs

Common languages for `language_id`:

| Language | ID |
|----------|-----|
| Python | 71 |
| C | 50 |
| C++ | 54 |
| Java | 62 |
| JavaScript | 63 |
| Go | 60 |
| Rust | 73 |

Get full list: https://rapidapi.com/judge0-official/api/judge0-ce (Documentation tab)

---

## Debug Checklist

### Is Django loading .env?

Add this temporarily to `views.py`:
```python
from django.conf import settings
print(f"API Key: {settings.JUDGE0_API_KEY[:10]}...")  # First 10 chars
print(f"API Host: {settings.JUDGE0_API_HOST}")
```

### Is the API key being sent?

Enable logging in settings.py (already done), then check console output during requests.

### Test API key format

Your key should:
- ✅ Be 32+ characters
- ✅ Not have spaces before/after
- ✅ Not be "your-rapidapi-key"
- ❌ Not be wrapped in quotes in .env

### Check RapidAPI Subscription

1. Go to https://rapidapi.com/user/me/subscriptions
2. Verify you're subscribed to "Judge0 CE"
3. Check if subscription is **Active**

### Monitor Network Requests

In Django, add this to `views.py` temporarily:
```python
logger.info(f"Headers: {headers}")
logger.info(f"URL: {settings.JUDGE0_API_URL}/submissions")
logger.info(f"Response Status: {submit_response.status_code}")
logger.info(f"Response Text: {submit_response.text}")
```

---

## API Response Examples

### ✅ Success - Code Executed

```json
{
  "stdout": "Hello, World!\n",
  "stderr": null,
  "compile_output": null,
  "message": null,
  "time": "0.124",
  "memory": 11392,
  "token": "abc123xyz",
  "status": {
    "id": 3,
    "description": "Accepted"
  }
}
```

### ❌ Compilation Error

```json
{
  "stdout": null,
  "stderr": null,
  "compile_output": "main.cpp:1:10: error: expected ';' after class definition",
  "message": null,
  "time": "0.045",
  "memory": 0,
  "token": "def456xyz",
  "status": {
    "id": 6,
    "description": "Compilation Error"
  }
}
```

### ❌ Runtime Error

```json
{
  "stdout": "",
  "stderr": "Traceback (most recent call last):\n  File \"...\", line 1, in <module>\n    ZeroDivisionError: division by zero",
  "compile_output": null,
  "message": null,
  "time": "0.023",
  "memory": 8024,
  "token": "ghi789xyz",
  "status": {
    "id": 5,
    "description": "Runtime Error"
  }
}
```

### ❌ 403 Forbidden (Invalid Key)

```json
{
  "message": "Unauthorized",
  "code": 401
}
```

---

## Quick Troubleshooting

| Symptom | Check |
|---------|-------|
| 403 Forbidden | API key invalid or `.env` not loaded |
| 400 Bad Request | Invalid `language_id` or malformed JSON |
| 429 Too Many Requests | Rate limited; add delay between requests |
| Token not returned | Code may have syntax error |
| Polling times out | Server might be slow; try longer timeout |
| stdout is null | Check stderr/compile_output for errors |

---

## Environment Variables Summary

```bash
# .env file (replace with YOUR values)
JUDGE0_API_KEY=your_actual_32_character_api_key_here
JUDGE0_API_HOST=judge0-ce.p.rapidapi.com
JUDGE0_API_URL=https://judge0-ce.p.rapidapi.com
DJANGO_SECRET_KEY=your_django_secret_key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

---

## Need More Help?

1. **Judge0 Docs**: https://api.judge0.com/
2. **RapidAPI Docs**: https://rapidapi.com/judge0-official/api/judge0-ce
3. **Check Django Logs**: `python manage.py runserver` and look for errors
4. **Test with curl first** to isolate if issue is Django or API
