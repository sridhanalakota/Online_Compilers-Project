# Online Compilers

A beginner-friendly Django project that provides user registration, login, dashboard, and an online compiler powered by Judge0 via RapidAPI.

## Features

✅ User registration & authentication  
✅ Code editor with syntax support (Python, C, C++, Java)  
✅ Real-time code execution via Judge0 API  
✅ Compilation history tracking  
✅ Error handling for compile/runtime errors  

## Requirements

- Python 3.11+
- SQLite (built into Python)
- `python-dotenv`
- `requests`

## Quick Start

### 1. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 2. Get Judge0 API Key

1. Go to https://rapidapi.com/judge0-official/api/judge0-ce
2. Click **"Subscribe"** (free tier available)
3. Copy your **API Key**
4. Paste it in `.env` file as `JUDGE0_API_KEY`

**📖 Detailed setup guide**: See [JUDGE0_API_SETUP.md](JUDGE0_API_SETUP.md)

### 3. Configure environment variables

```bash
copy .env.example .env
```

Edit `.env` and add your RapidAPI key:

```env
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost

# Your actual RapidAPI key from Judge0 subscription
JUDGE0_API_KEY=your-actual-api-key
JUDGE0_API_HOST=judge0-ce.p.rapidapi.com
JUDGE0_API_URL=https://judge0-ce.p.rapidapi.com
```

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Start development server

```bash
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser.

## Troubleshooting

**Getting 403 Forbidden error?**

See [JUDGE0_API_SETUP.md](JUDGE0_API_SETUP.md#debug-checklist) for detailed debugging steps.

**Quick checks:**
- ✅ Is your RapidAPI key valid? (not "your-rapidapi-key")
- ✅ Is subscription active on RapidAPI?
- ✅ Are there spaces before/after the key in `.env`?
- ✅ Did you use correct header names? (lowercase `x-rapidapi-key`)

## Testing API Locally

Test the Judge0 API before running Django:

```bash
# Simple curl test
curl -X POST "https://judge0-ce.p.rapidapi.com/submissions?base64_encoded=false&wait=true" \
  -H "content-type: application/json" \
  -H "x-rapidapi-key: YOUR_API_KEY" \
  -H "x-rapidapi-host: judge0-ce.p.rapidapi.com" \
  -d '{"language_id": 71, "source_code": "print(\"Hello\")"}'
```

Or use Postman - see [JUDGE0_API_SETUP.md](JUDGE0_API_SETUP.md#testing-with-postman).

## Project Structure

```
online_compilers/
├── compilersapp/              # Main Django app
│   ├── views.py              # API integration & business logic
│   ├── forms.py              # User & code submission forms
│   ├── models.py             # Database models
│   ├── urls.py               # URL routing
│   ├── templates/            # HTML templates
│   └── static/               # CSS & JavaScript
├── online_compilers/          # Django project settings
│   ├── settings.py           # Configuration (API keys, logging)
│   ├── urls.py               # Project-level routing
│   └── wsgi.py
├── .env                       # Environment variables (⚠️ don't commit)
├── .env.example              # Example .env template
├── manage.py                 # Django management
└── requirements.txt          # Python dependencies
```

## API Integration Details

### How It Works

1. **User submits code** → Django view receives POST request
2. **Validate API credentials** → Check .env is loaded correctly
3. **Send to Judge0** → POST request with code + language_id
4. **Get token** → Judge0 responds with submission token
5. **Poll for results** → GET request every 1 second (max 15 seconds)
6. **Return output** → Display stdout or compile/runtime errors
7. **Save history** → Store in database for user reference

### Supported Languages

| Language | ID |
|----------|-----|
| Python   | 71 |
| C        | 50 |
| C++      | 54 |
| Java     | 62 |

[See more languages →](JUDGE0_API_SETUP.md#language-ids)

## Settings & Logging

The app includes comprehensive logging:

- **File**: `online_compilers/settings.py`
- **Features**:
  - Validates API key is loaded
  - Logs submission tokens for debugging
  - Tracks HTTP status codes (403, 401, 400, etc.)
  - Logs polling attempts and final results

Check console output during `python manage.py runserver` for detailed logs.

## Common Issues

| Issue | Solution |
|-------|----------|
| 403 Forbidden | API key invalid. See [setup guide](JUDGE0_API_SETUP.md#why-403-forbidden) |
| No API response | Check internet connection & RapidAPI dashboard |
| Timeout errors | Judge0 server slow; code includes 15s polling with 1s intervals |
| Module not found | Run `pip install -r requirements.txt` |

## License

MIT - Feel free to use for learning!

## Judge0 RapidAPI Notes

- Use RapidAPI to subscribe to Judge0.
- Set `JUDGE0_API_KEY` and `JUDGE0_API_HOST` in `.env`.
- The code submission calls `/submissions` and checks the result until finished.
