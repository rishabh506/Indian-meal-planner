Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms

function Create-PlaceholderImage {
    param([string]$filename, [string]$text)
    
    $width = 1200
    $height = 800
    
    $bitmap = New-Object System.Drawing.Bitmap $width, $height
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    
    # Background
    $graphics.Clear([System.Drawing.Color]::White)
    
    # Title
    $titleFont = New-Object System.Drawing.Font("Arial", 24, [System.Drawing.FontStyle]::Bold)
    $titleBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::DarkBlue)
    $titleSize = $graphics.MeasureString($text, $titleFont)
    $titleX = ($width - $titleSize.Width) / 2
    $titleY = 50
    $graphics.DrawString($text, $titleFont, $titleBrush, $titleX, $titleY)
    
    # Subtitle
    $subtitleFont = New-Object System.Drawing.Font("Arial", 14)
    $subtitleBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::Gray)
    $subtitle = "Smart Indian Meal Planning System"
    $subtitleSize = $graphics.MeasureString($subtitle, $subtitleFont)
    $subtitleX = ($width - $subtitleSize.Width) / 2
    $subtitleY = $titleY + $titleSize.Height + 20
    $graphics.DrawString($subtitle, $subtitleFont, $subtitleBrush, $subtitleX, $subtitleY)
    
    # Feature description
    $descFont = New-Object System.Drawing.Font("Arial", 12)
    $descBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::Black)
    $descriptions = @(
        "AI-powered Indian meal planning",
        "Cost optimization in INR",
        "Multiple Indian stores",
        "Real-time analytics",
        "Pantry management"
    )
    
    $y = $subtitleY + $subtitleSize.Height + 60
    foreach ($desc in $descriptions) {
        $descSize = $graphics.MeasureString($desc, $descFont)
        $descX = ($width - $descSize.Width) / 2
        $graphics.DrawString($desc, $descFont, $descBrush, $descX, $y)
        $y += $descSize.Height + 15
    }
    
    # Footer
    $footerFont = New-Object System.Drawing.Font("Arial", 10)
    $footerBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::LightGray)
    $footer = "Screenshot placeholder - replace with actual application screenshot"
    $footerSize = $graphics.MeasureString($footer, $footerFont)
    $footerX = ($width - $footerSize.Width) / 2
    $footerY = $height - 40
    $graphics.DrawString($footer, $footerFont, $footerBrush, $footerX, $footerY)
    
    # Save
    $directory = "assets\screenshots"
    if (-not (Test-Path $directory)) {
        New-Item -ItemType Directory -Path $directory -Force
    }
    
    $filepath = Join-Path $directory $filename
    $bitmap.Save($filepath, [System.Drawing.Imaging.ImageFormat]::Png)
    
    # Cleanup
    $graphics.Dispose()
    $bitmap.Dispose()
    $titleFont.Dispose()
    $titleBrush.Dispose()
    $subtitleFont.Dispose()
    $subtitleBrush.Dispose()
    $descFont.Dispose()
    $descBrush.Dispose()
    $footerFont.Dispose()
    $footerBrush.Dispose()
    
    Write-Host "Created placeholder: $filepath"
}

# Create all required placeholder images
Create-PlaceholderImage "dashboard.png" "Dashboard Overview"
Create-PlaceholderImage "dashboard-feature.png" "Dashboard Features"
Create-PlaceholderImage "meal-planning.png" "Meal Planning"
Create-PlaceholderImage "shopping-list.png" "Shopping List"
Create-PlaceholderImage "store-comparison.png" "Store Comparison"
Create-PlaceholderImage "pantry-management.png" "Pantry Management"
Create-PlaceholderImage "recipe-browser.png" "Recipe Browser"
Create-PlaceholderImage "analytics.png" "Analytics"
Create-PlaceholderImage "main-navigation.png" "Main Navigation"
Create-PlaceholderImage "preferences-setup.png" "Preferences Setup"
Create-PlaceholderImage "generate-plan.png" "Generate Meal Plan"
Create-PlaceholderImage "shopping-optimization.png" "Shopping Optimization"
Create-PlaceholderImage "progress-tracking.png" "Progress Tracking"

Write-Host "All placeholder images created successfully!"
