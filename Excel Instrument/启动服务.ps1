# Excel Watermark Service - PowerShell启动脚本
# 更好的Unicode支持，避免批处理编码问题

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "  Excel水印服务 - PowerShell启动工具" -ForegroundColor Green
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# 步骤1: 清理Python进程
Write-Host "[1/4] 检查并清理冲突的端口占用..." -ForegroundColor Yellow

$processes = Get-Process python -ErrorAction SilentlyContinue
if ($processes) {
    Write-Host "检测到Python进程在运行，正在清理..." -ForegroundColor Red
    $processes | Stop-Process -Force
    Start-Sleep -Seconds 2
    Write-Host "[OK] 进程清理完成" -ForegroundColor Green
} else {
    Write-Host "[OK] 没有Python进程运行" -ForegroundColor Green
}
Write-Host ""

# 步骤2: 检查Python环境
Write-Host "[2/4] 检查Python环境..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host $pythonVersion -ForegroundColor White
    Write-Host "[OK] Python已安装" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] 未找到Python，请先安装Python 3.7+" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}
Write-Host ""

# 步骤3: 检查依赖库
Write-Host "[3/4] 检查依赖库..." -ForegroundColor Yellow
try {
    python -c "import flask" 2>&1 | Out-Null
    Write-Host "[OK] Flask已安装" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Flask未安装，正在安装..." -ForegroundColor Yellow
    pip install flask flask-cors openpyxl pillow
}
Write-Host ""

# 步骤4: 启动服务
Write-Host "[4/4] 启动Excel水印服务..." -ForegroundColor Yellow
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "服务将在以下地址启动：" -ForegroundColor White
Write-Host "  后端服务: http://localhost:8765" -ForegroundColor Cyan
Write-Host "  前端页面: http://localhost:8000" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "提示：" -ForegroundColor Yellow
Write-Host "  - 请不要关闭此窗口" -ForegroundColor White
Write-Host "  - 停止服务请按 Ctrl+C" -ForegroundColor White
Write-Host "  - 在浏览器中打开 http://localhost:8000/test_watermark_service.html 测试" -ForegroundColor White
Write-Host ""

$continue = Read-Host "按回车键启动服务"
Write-Host ""
Write-Host "正在启动服务..." -ForegroundColor Yellow
Write-Host ""

# 切换到脚本目录
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# 启动后端服务
Write-Host "启动后端服务..." -ForegroundColor Cyan
$backendJob = Start-Job -ScriptBlock {
    param($path)
    Set-Location $path
    python server.py
} -ArgumentList $scriptPath -Name "BackendServer"

# 等待后端服务启动
Start-Sleep -Seconds 3

# 检查服务是否启动成功
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8765/health" -TimeoutSec 5
    Write-Host ""
    Write-Host "[OK] 后端服务启动成功！" -ForegroundColor Green
    Write-Host ""
    Write-Host "正在启动前端HTTP服务器..." -ForegroundColor Cyan
    Write-Host ""

    # 启动前端HTTP服务器
    $frontendJob = Start-Job -ScriptBlock {
        param($path)
        Set-Location $path
        python -m http.server 8000
    } -ArgumentList $scriptPath -Name "FrontendServer"

    Start-Sleep -Seconds 2

    Write-Host ""
    Write-Host "======================================================" -ForegroundColor Green
    Write-Host "  [SUCCESS] 所有服务已成功启动！" -ForegroundColor Green
    Write-Host "======================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "访问地址：" -ForegroundColor White
    Write-Host "  • 测试页面: http://localhost:8000/test_watermark_service.html" -ForegroundColor Cyan
    Write-Host "  • 主功能:   http://localhost:8000/function_pages/watermark/add_watermark_to_images.html" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "提示：两个服务会在后台运行" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "要停止服务，请按 Ctrl+C 或关闭此窗口" -ForegroundColor Yellow
    Write-Host ""

    # 保持脚本运行
    try {
        while ($true) {
            Start-Sleep -Seconds 60
        }
    } catch [System.Management.Automation.PipelineStoppedException] {
        Write-Host ""
        Write-Host "正在停止服务..." -ForegroundColor Yellow

        # 停止所有作业
        Stop-Job -Name "BackendServer" -Force
        Stop-Job -Name "FrontendServer" -Force
        Remove-Job -Name "BackendServer" -Force
        Remove-Job -Name "FrontendServer" -Force

        Write-Host "[OK] 所有服务已停止" -ForegroundColor Green
    }

} catch {
    Write-Host ""
    Write-Host "[ERROR] 后端服务启动失败！" -ForegroundColor Red
    Write-Host "错误信息: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "可能的原因：" -ForegroundColor Yellow
    Write-Host "  1. Python未正确安装" -ForegroundColor White
    Write-Host "  2. 依赖库未安装（运行: pip install flask flask-cors openpyxl pillow）" -ForegroundColor White
    Write-Host "  3. 端口被占用（运行: taskkill /F /IM python.exe 清理）" -ForegroundColor White
    Write-Host "  4. server.py 文件损坏或有错误" -ForegroundColor White
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}
