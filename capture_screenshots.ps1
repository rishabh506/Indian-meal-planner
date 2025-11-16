Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Web

function Take-Screenshot {
    param([string]$filename)
    
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen
    $bitmap = New-Object System.Drawing.Bitmap $screen.Bounds.Width, $screen.Bounds.Height
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.CopyFromScreen($screen.Bounds.Location, [System.Drawing.Point]::Empty, $screen.Bounds.Size)
    
    $directory = "assets\screenshots"
    if (-not (Test-Path $directory)) {
        New-Item -ItemType Directory -Path $directory -Force
    }
    
    $filepath = Join-Path $directory $filename
    $bitmap.Save($filepath, [System.Drawing.Imaging.ImageFormat]::Png)
    $graphics.Dispose()
    $bitmap.Dispose()
    
    Write-Host "Screenshot saved: $filepath"
}

# Wait a bit for the app to load
Start-Sleep -Seconds 3

# Take screenshots of different pages
Take-Screenshot "dashboard.png"

Write-Host "Screenshots captured successfully!"
