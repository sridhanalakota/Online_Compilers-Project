# Test Judge0 API with PowerShell
# Usage: .\test_judge0.ps1 -ApiKey "YOUR_API_KEY"

param(
    [Parameter(Mandatory=$false)]
    [string]$ApiKey = ""
)

if ([string]::IsNullOrWhiteSpace($ApiKey)) {
    Write-Host ""
    Write-Host "========== Judge0 API Test ==========" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage: .\test_judge0.ps1 -ApiKey 'YOUR_API_KEY'" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Steps:" -ForegroundColor Green
    Write-Host "1. Get your API key from: https://rapidapi.com/judge0-official/api/judge0-ce" 
    Write-Host "2. Run: .\test_judge0.ps1 -ApiKey 'your-actual-api-key'"
    Write-Host ""
    Write-Host "Example:" -ForegroundColor Green
    Write-Host '.\test_judge0.ps1 -ApiKey "abc123xyz789abc123xyz789abc123"'
    Write-Host ""
    exit
}

$Host_Header = "judge0-ce.p.rapidapi.com"
$Url = "https://judge0-ce.p.rapidapi.com/submissions?base64_encoded=false&wait=true"

Write-Host ""
Write-Host "========== Judge0 API Test ==========" -ForegroundColor Cyan
Write-Host "API Key: $($ApiKey.Substring(0, [Math]::Min(10, $ApiKey.Length)))... (hidden)" -ForegroundColor Yellow
Write-Host "Host: $Host_Header" -ForegroundColor Yellow
Write-Host ""
Write-Host "Sending Python code: print('Hello from Judge0!')" -ForegroundColor Green
Write-Host ""

$Headers = @{
    "content-type"      = "application/json"
    "x-rapidapi-key"    = $ApiKey
    "x-rapidapi-host"   = $Host_Header
}

$Body = @{
    language_id  = 71
    source_code  = 'print("Hello from Judge0!")'
} | ConvertTo-Json

try {
    $Response = Invoke-RestMethod -Uri $Url -Method Post -Headers $Headers -Body $Body -ErrorAction Stop
    
    Write-Host "✅ SUCCESS!" -ForegroundColor Green
    Write-Host ""
    $Response | ConvertTo-Json | Write-Host -ForegroundColor Cyan
    
    if ($Response.stdout) {
        Write-Host ""
        Write-Host "📤 Output: $($Response.stdout)" -ForegroundColor Green
    }
    
    if ($Response.status.description) {
        Write-Host "Status: $($Response.status.description)" -ForegroundColor Green
    }
    
} catch {
    Write-Host "❌ ERROR!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Status Code: $($_.Exception.Response.StatusCode)" -ForegroundColor Red
    Write-Host "Message: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "If 403 or 401, your API key is invalid." -ForegroundColor Yellow
    Write-Host "If 400, check your code syntax or parameters." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Check JUDGE0_API_SETUP.md for troubleshooting" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "========== End Test ==========" -ForegroundColor Cyan
Write-Host ""
