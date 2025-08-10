# Create the 'models' folder if it doesn't exist
if (!(Test-Path -Path "models")) {
    New-Item -ItemType Directory -Path "models" | Out-Null
}

# Move into the 'models' folder
Set-Location "models"

# Check if yolov8n.pt already exists
if (!(Test-Path -Path "yolov8n.pt")) {
    Write-Host "Downloading yolov8n.pt..."
    Invoke-WebRequest -Uri "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt" -OutFile "yolov8n.pt"
} else {
    Write-Host "yolov8n.pt already exists."
}
