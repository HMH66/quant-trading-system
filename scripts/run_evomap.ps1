# EvoMap 自我进化分析脚本
# 功能: 分析OpenClaw日志，生成修复建议

$ErrorActionPreference = "Continue"

# 配置
$EvoMapPath = "C:\Users\86139\.openclaw\workspace\evolver-main"
$SessionLogsPath = "C:\Users\86139\.openclaw\agents\main\sessions"
$OutputPath = "C:\Users\86139\.openclaw\workspace\reports\evomap_report.md"

Write-Host "=== EvoMap 自我进化分析 ===" -ForegroundColor Cyan
Write-Host "时间: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Host "日志路径: $SessionLogsPath"
Write-Host ""

# 进入目录
Set-Location $EvoMapPath

# 设置环境变量
$env:SESSION_LOGS_PATH = $SessionLogsPath
$env:EVOLVE_STRATEGY = "repair-only"

# 运行 EvoMap (审查模式)
Write-Host "正在运行 EvoMap 分析（审查模式）..." -ForegroundColor Yellow

try {
    $output = & node index.js run --review 2>&1 | Out-String
    
    Write-Host "=== EvoMap 输出 ===" -ForegroundColor Cyan
    Write-Host $output
    
    # 解析输出
    $report = @"
# EvoMap 自我进化报告

**时间**: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')

## 分析结果

```
$output
```

## 建议

请查看上方分析结果，如有修复建议，请审核后执行。

---
*由 OpenClaw EvoMap 集成生成*
"@
    
    # 保存报告
    $report | Out-File -FilePath $OutputPath -Encoding UTF8
    
    Write-Host ""
    Write-Host "报告已保存到: $OutputPath" -ForegroundColor Green
    
} catch {
    Write-Host "错误: $_" -ForegroundColor Red
}
