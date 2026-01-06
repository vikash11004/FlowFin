# Quick Start - Credit Scoring MVP
# Run this script to test the complete system

Write-Host "🚀 Privacy-First Credit Scoring MVP - Quick Start" -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (!(Test-Path "credit_model.pkl")) {
    Write-Host "❌ Model not found. Training model first..." -ForegroundColor Yellow
    python src\model\train.py
    Write-Host ""
}

# Start the API server in background
Write-Host "🌐 Starting FastAPI server..." -ForegroundColor Green
$job = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    python src\api\app.py
}

# Wait for server to start
Start-Sleep -Seconds 3

Write-Host "✅ Server started! PID: $($job.Id)" -ForegroundColor Green
Write-Host ""

# Test the API
Write-Host "🧪 Running API tests..." -ForegroundColor Cyan
Write-Host ""

# Test 1: Health check
Write-Host "1️⃣  Testing health endpoint..." -ForegroundColor Yellow
$health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
Write-Host "   Status: $($health.status)" -ForegroundColor Green
Write-Host "   Model loaded: $($health.model_loaded)" -ForegroundColor Green
Write-Host ""

# Test 2: Upload data
Write-Host "2️⃣  Uploading transaction data..." -ForegroundColor Yellow
$filePath = "data\raw\transactions.csv"
$fileBytes = [System.IO.File]::ReadAllBytes((Resolve-Path $filePath))
$fileContent = [System.Text.Encoding]::GetEncoding('iso-8859-1').GetString($fileBytes)
$boundary = [System.Guid]::NewGuid().ToString()
$LF = "`r`n"
$bodyLines = (
    "--$boundary",
    "Content-Disposition: form-data; name=`"file`"; filename=`"transactions.csv`"",
    "Content-Type: text/csv$LF",
    $fileContent,
    "--$boundary--$LF"
) -join $LF

try {
    $upload = Invoke-RestMethod -Uri "http://localhost:8000/upload" -Method Post -ContentType "multipart/form-data; boundary=$boundary" -Body $bodyLines
    Write-Host "   ✅ Uploaded successfully" -ForegroundColor Green
    Write-Host "   Message: $($upload.message)" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Upload failed (may already be uploaded)" -ForegroundColor Yellow
}
Write-Host ""

# Test 3: Generate synthetic
Write-Host "3️⃣  Generating synthetic data..." -ForegroundColor Yellow
try {
    $synthetic = Invoke-RestMethod -Uri "http://localhost:8000/generate-synthetic?n_synthetic=1000" -Method Post
    Write-Host "   ✅ Generated $($synthetic.synthetic_transactions) transactions" -ForegroundColor Green
    Write-Host "   Privacy safe: $($synthetic.privacy_safe)" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Generation failed (may already exist)" -ForegroundColor Yellow
}
Write-Host ""

# Test 4: Calculate score
Write-Host "4️⃣  Calculating credit score..." -ForegroundColor Yellow
try {
    $score = Invoke-RestMethod -Uri "http://localhost:8000/credit-score" -Method Post
    Write-Host ""
    Write-Host "   🎯 CREDIT SCORE RESULT:" -ForegroundColor Cyan
    Write-Host "   ======================" -ForegroundColor Cyan
    Write-Host "   Score: $($score.credit_score) $($score.risk_emoji)" -ForegroundColor Green
    Write-Host "   Risk Level: $($score.risk_level)" -ForegroundColor Green
    Write-Host "   Privacy Safe: $($score.privacy_safe)" -ForegroundColor Green
    Write-Host ""
    Write-Host "   📖 Explanation:" -ForegroundColor Cyan
    Write-Host "   $($score.explanation)" -ForegroundColor White
    Write-Host ""
    Write-Host "   🔍 Top Contributing Features:" -ForegroundColor Cyan
    foreach ($feat in $score.top_features[0..4]) {
        Write-Host "      • $($feat.feature): $([math]::Round($feat.value, 4)) (importance: $([math]::Round($feat.importance, 4)))" -ForegroundColor White
    }
} catch {
    Write-Host "   ❌ Scoring failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "✅ Quick start complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📖 Next steps:" -ForegroundColor Cyan
Write-Host "   • Visit http://localhost:8000/docs for interactive API docs"
Write-Host "   • Read README.md for privacy philosophy"
Write-Host "   • Check DEMO_SUMMARY.md for complete system overview"
Write-Host ""
Write-Host "🛑 To stop the server:" -ForegroundColor Yellow
Write-Host "   Stop-Job -Id $($job.Id)"
Write-Host "   Remove-Job -Id $($job.Id)"
Write-Host ""
