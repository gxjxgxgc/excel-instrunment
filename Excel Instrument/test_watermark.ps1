$url = 'http://localhost:8765/insert-watermark'
$filePath = 'c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument\test_watermark.xlsx'

$boundary = [System.Guid]::NewGuid().ToString()
$LF = "`r`n"

$bodyLines = (
    "--$boundary",
    'Content-Disposition: form-data; name="file"; filename="test_watermark.xlsx"',
    'Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    "",
    [System.IO.File]::ReadAllBytes($filePath),
    "--$boundary",
    'Content-Disposition: form-data; name="watermark_type"',
    "",
    "text",
    "--$boundary",
    'Content-Disposition: form-data; name="text"',
    "",
    "测试水印",
    "--$boundary",
    'Content-Disposition: form-data; name="font_size"',
    "",
    "36",
    "--$boundary",
    'Content-Disposition: form-data; name="color"',
    "",
    "#FF0000",
    "--$boundary",
    'Content-Disposition: form-data; name="opacity"',
    "",
    "0.3",
    "--$boundary",
    'Content-Disposition: form-data; name="rotation"',
    "",
    "45",
    "--$boundary--",
    ""
)

$body = $bodyLines -join $LF

try {
    $response = Invoke-WebRequest -Uri $url -Method Post -ContentType "multipart/form-data; boundary=$boundary" -Body $body -TimeoutSec 60
    Write-Host "状态码: $($response.StatusCode)"
    Write-Host "响应: $($response.Content)"
} catch {
    Write-Host "错误: $($_.Exception.Message)"
}
