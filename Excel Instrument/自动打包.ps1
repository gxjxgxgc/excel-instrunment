# -*- coding: utf-8 -*-
# Excel Instrument 自动打包脚本

$ErrorActionPreference = "Continue"
$host.UI.RawUI.WindowTitle = "Excel Instrument 打包中..."

$rootPath = "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"
$logPath = Join-Path $rootPath "打包输出.log"
$pythonPath = "D:\JetBrains\pycharm2024\Python313\python.exe"

Write-Host "====================================" -ForegroundColor Green
Write-Host "开始打包 Excel Instrument" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green
Write-Host "工作目录: $rootPath"
Write-Host "Python路径: $pythonPath"
Write-Host "日志文件: $logPath"
Write-Host "开始时间: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Host ""

Set-Location $rootPath

# 执行打包
$process = Start-Process -FilePath $pythonPath -ArgumentList "build_exe.py" -NoNewWindow -Wait -PassThru -RedirectStandardOutput $logPath -RedirectStandardError "$logPath.err"

Write-Host "结束时间: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Host "退出代码: $($process.ExitCode)"
Write-Host ""

if ($process.ExitCode -eq 0) {
    Write-Host "====================================" -ForegroundColor Green
    Write-Host "打包成功！" -ForegroundColor Green
    Write-Host "====================================" -ForegroundColor Green

    $exePath = Join-Path $rootPath "dist\Excel_Instrument.exe"
    if (Test-Path $exePath) {
        Write-Host "可执行文件: $exePath" -ForegroundColor Cyan
        $fileInfo = Get-Item $exePath
        Write-Host "文件大小: $([math]::Round($fileInfo.Length / 1MB, 2)) MB" -ForegroundColor Cyan
        Write-Host "创建时间: $($fileInfo.CreationTime)" -ForegroundColor Cyan
    }
} else {
    Write-Host "====================================" -ForegroundColor Red
    Write-Host "打包失败！" -ForegroundColor Red
    Write-Host "====================================" -ForegroundColor Red
    Write-Host "错误代码: $($process.ExitCode)" -ForegroundColor Red
    Write-Host "请查看日志文件: $logPath" -ForegroundColor Red
}

Write-Host ""
Write-Host "按任意键退出..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
