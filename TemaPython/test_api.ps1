# PowerShell script to test the Image Processing API with Visual Analysis
# Make sure your server is running first!

Write-Host "Testing Image Processing API with Visual Analysis" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Cyan

# Test 1: Check if API is running
Write-Host "`nStep 1: Testing API connectivity..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/" -Method GET
    if ($response.StatusCode -eq 200) {
        Write-Host "API is running and accessible!" -ForegroundColor Green
    } else {
        Write-Host "API returned status: $($response.StatusCode)" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "Cannot connect to API. Make sure server is running!" -ForegroundColor Red
    Write-Host "Start server with: .\.venv\Scripts\python -m uvicorn uvicorn_app:app --reload" -ForegroundColor Yellow
    exit 1
}

# Test 2: Process an image
Write-Host "`nStep 2: Processing image with your parameters..." -ForegroundColor Yellow

$processData = @{
    resize = @(800, 600)
    rotate = 0
    convert_format = "PNG"
    blur = 2.0
    sharpen = $false
    grayscale = $true
    edge_detection = $false
    libraries = @("opencv", "pillow")
} | ConvertTo-Json

try {
    $processResponse = Invoke-WebRequest -Uri "http://localhost:8000/process/local?path=erininipinsta44.png" -Method POST -Body $processData -ContentType "application/json"
    
    if ($processResponse.StatusCode -eq 200) {
        Write-Host "Image processing successful!" -ForegroundColor Green
        $processResult = $processResponse.Content | ConvertFrom-Json
        Write-Host "Processed $($processResult.results.Count) libraries" -ForegroundColor Cyan
    } else {
        Write-Host "Image processing failed: $($processResponse.StatusCode)" -ForegroundColor Red
        Write-Host $processResponse.Content
        exit 1
    }
} catch {
    Write-Host "Error processing image: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test 3: Get visual analysis
Write-Host "`nStep 3: Generating visual analysis..." -ForegroundColor Yellow

try {
    $analyzeResponse = Invoke-WebRequest -Uri "http://localhost:8000/analyze" -Method POST -Body ($processResult | ConvertTo-Json) -ContentType "application/json"
    
    if ($analyzeResponse.StatusCode -eq 200) {
        Write-Host "Visual analysis successful!" -ForegroundColor Green
        
        $analysisResult = $analyzeResponse.Content | ConvertFrom-Json
        
        # Display results
        Write-Host "`nAnalysis Results:" -ForegroundColor Cyan
        Write-Host "=" * 30
        Write-Host "Total Results: $($analysisResult.total_results)" -ForegroundColor White
        Write-Host "Libraries Used: $($analysisResult.libraries_used -join ', ')" -ForegroundColor White
        
        # Show insights
        Write-Host "`nKey Insights:" -ForegroundColor Yellow
        foreach ($insight in $analysisResult.insights) {
            Write-Host "   $insight" -ForegroundColor White
        }
        
        # Show available charts
        Write-Host "`nAvailable Visual Charts:" -ForegroundColor Yellow
        foreach ($chart in $analysisResult.chart_descriptions.PSObject.Properties) {
            Write-Host "   $($chart.Name): $($chart.Value)" -ForegroundColor White
        }
        
        Write-Host "`nVisual Analysis Complete!" -ForegroundColor Green
        Write-Host "You now have visual charts instead of just text!" -ForegroundColor Cyan
        Write-Host "The charts are base64-encoded images in the response" -ForegroundColor Yellow
        
    } else {
        Write-Host "Analysis failed: $($analyzeResponse.StatusCode)" -ForegroundColor Red
        Write-Host $analyzeResponse.Content
    }
} catch {
    Write-Host "Error getting analysis: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`nTest completed! Check the response for your visual charts." -ForegroundColor Green
