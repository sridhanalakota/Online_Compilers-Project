@echo off
REM Test Judge0 API with curl (Windows)
REM Usage: test_judge0.bat YOUR_API_KEY_HERE

if "%1"=="" (
    echo.
    echo Usage: test_judge0.bat YOUR_API_KEY_HERE
    echo.
    echo Steps:
    echo 1. Get your API key from: https://rapidapi.com/judge0-official/api/judge0-ce
    echo 2. Run: test_judge0.bat your-actual-api-key
    echo.
    echo Example:
    echo test_judge0.bat abc123xyz789abc123xyz789abc123xyz789
    echo.
    exit /b 1
)

set API_KEY=%1
set HOST=judge0-ce.p.rapidapi.com
set URL=https://judge0-ce.p.rapidapi.com/submissions?base64_encoded=false^&wait=true

echo.
echo ===== Judge0 API Test =====
echo API Key: %API_KEY:~0,10%... (hidden)
echo Host: %HOST%
echo.
echo Sending Python code: print("Hello from Judge0!")
echo.

curl -X POST "%URL%" ^
  -H "content-type: application/json" ^
  -H "x-rapidapi-key: %API_KEY%" ^
  -H "x-rapidapi-host: %HOST%" ^
  -d "{\"language_id\": 71, \"source_code\": \"print(\"Hello from Judge0!\")\"}"

echo.
echo ===== End Test =====
echo.
echo If you got a response with "stdout": "Hello from Judge0!", your API key works!
echo If you got an error, check: JUDGE0_API_SETUP.md
