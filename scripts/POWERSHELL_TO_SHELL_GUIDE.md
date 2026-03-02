# PowerShell → Shell 脚本转换指南

## 📋 核心区别

| 功能 | PowerShell (Windows) | Shell (macOS/Linux) |
|------|---------------------|---------------------|
| **变量** | `$var = "value"` | `var="value"` |
| **输出** | `Write-Host "text"` | `echo "text"` |
| **文件读取** | `Get-Content file.txt` | `cat file.txt` |
| **条件判断** | `if ($x -eq 1) { }` | `if [ $x -eq 1 ]; then` |
| **循环** | `foreach ($i in $list) { }` | `for i in ${list[@]}; do` |
| **函数** | `function Test { }` | `test() { }` |
| **注释** | `# comment` | `# comment` |

---

## 🔄 常见转换示例

### 1. 变量声明

```powershell
# PowerShell
$name = "老大"
$port = 8080
$path = "C:\Users\86139\Desktop"
```

```bash
# Shell
name="老大"
port=8080
path="/Users/86139/Desktop"
```

---

### 2. 输出信息

```powershell
# PowerShell
Write-Host "开始处理..."
Write-Host "文件: $fileName"
Write-Error "出错了"
```

```bash
# Shell
echo "开始处理..."
echo "文件: $fileName"
echo "出错了" >&2
```

---

### 3. 条件判断

```powershell
# PowerShell
if ($status -eq "success") {
    Write-Host "成功"
} elseif ($status -eq "failed") {
    Write-Host "失败"
} else {
    Write-Host "未知状态"
}
```

```bash
# Shell
if [ "$status" = "success" ]; then
    echo "成功"
elif [ "$status" = "failed" ]; then
    echo "失败"
else
    echo "未知状态"
fi
```

---

### 4. 文件存在检查

```powershell
# PowerShell
if (Test-Path "file.txt") {
    Write-Host "文件存在"
}
```

```bash
# Shell
if [ -f "file.txt" ]; then
    echo "文件存在"
fi
```

---

### 5. 目录存在检查

```powershell
# PowerShell
if (-not (Test-Path "folder")) {
    New-Item -ItemType Directory -Name "folder"
}
```

```bash
# Shell
if [ ! -d "folder" ]; then
    mkdir -p "folder"
fi
```

---

### 6. 循环遍历

```powershell
# PowerShell
$files = Get-ChildItem "*.txt"
foreach ($file in $files) {
    Write-Host $file.Name
}
```

```bash
# Shell
for file in *.txt; do
    echo "$file"
done
```

---

### 7. 读取文件

```powershell
# PowerShell
$content = Get-Content "file.txt"
foreach ($line in $content) {
    Write-Host $line
}
```

```bash
# Shell
while IFS= read -r line; do
    echo "$line"
done < "file.txt"
```

---

### 8. 字符串处理

```powershell
# PowerShell
$name = "test.txt"
$ext = $name.Substring($name.LastIndexOf(".") + 1)
$base = $name -replace "\.[^.]*$", ""
```

```bash
# Shell
name="test.txt"
ext="${name##*.}"  # 提取扩展名
base="${name%.*}"   # 提取文件名（不含扩展名）
```

---

### 9. 获取日期

```powershell
# PowerShell
$date = Get-Date -Format "yyyyMMdd_HHmmss"
$backupName = "backup_$date.tar.gz"
```

```bash
# Shell
date=$(date +%Y%m%d_%H%M%S)
backupName="backup_${date}.tar.gz"
```

---

### 10. 调用外部命令

```powershell
# PowerShell
$output = & "C:\Program Files\test.exe" "arg1" "arg2"
$exitCode = $LASTEXITCODE
```

```bash
# Shell
output=$(command arg1 arg2)
exitCode=$?
```

---

### 11. 错误处理

```powershell
# PowerShell
try {
    Invoke-WebRequest -Uri "https://api.tavily.com"
} catch {
    Write-Host "请求失败: $_"
}
```

```bash
# Shell
if curl -s -o /dev/null -w "%{http_code}" "https://api.tavily.com" | grep -q "200"; then
    echo "请求成功"
else
    echo "请求失败"
fi
```

---

### 12. 参数传递

```powershell
# PowerShell: script.ps1
param(
    [string]$name,
    [int]$port = 8080,
    [switch]$verbose
)

if ($verbose) {
    Write-Host "调试模式开启"
}
Write-Host "名称: $name, 端口: $port"
```

```bash
# Shell: script.sh
#!/bin/bash

name="${1:-default}"
port="${2:-8080}"
verbose="$3"

if [ "$verbose" = "-v" ] || [ "$verbose" = "--verbose" ]; then
    echo "调试模式开启"
fi
echo "名称: $name, 端口: $port"
```

---

### 13. API 调用

```powershell
# PowerShell - Tavily API
$response = Invoke-RestMethod -Uri "https://api.tavily.com/search" `
    -Method Post `
    -ContentType "application/json" `
    -Body '{"query": "test"}'

$results = $response.results
```

```bash
# Shell - Tavily API
response=$(curl -s -X POST "https://api.tavily.com/search" \
    -H "Content-Type: application/json" \
    -d '{"query": "test"}')

# 解析 JSON
echo "$response" | jq '.results'
```

---

### 14. 发送 Telegram 消息

```powershell
# PowerShell
$botToken = "YOUR_BOT_TOKEN"
$chatId = "1962388375"
$message = "测试消息"

$url = "https://api.telegram.org/bot$botToken/sendMessage"
$body = @{
    chat_id = $chatId
    text = $message
} | ConvertTo-Json

Invoke-RestMethod -Uri $url -Method Post -Body $body
```

```bash
# Shell
botToken="YOUR_BOT_TOKEN"
chatId="1962388375"
message="测试消息"

curl -s -X POST "https://api.telegram.org/bot${botToken}/sendMessage" \
    -H "Content-Type: application/json" \
    -d "{\"chat_id\": \"$chatId\", \"text\": \"$message\"}"
```

---

## 🎯 实际转换示例

### 示例：关闭显示器脚本

**PowerShell (turn_off_monitor.ps1)**:

```powershell
# 关闭 Windows 显示器
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.SendKeys]::SendWait("{F15}")
```

**Shell (turn_off_monitor.sh)**:

```bash
#!/bin/bash
# macOS 关闭显示器

# 方法1: 使用 pmset（推荐）
pmset displaysleepnow

# 方法2: 使用 AppleScript
# osascript -e 'tell application "System Events" to sleep'

echo "显示器将在 5 秒后关闭..."
sleep 5
```

---

### 示例：API 监控脚本

**PowerShell (monitor_tavily_usage.ps1)**:

```powershell
$apiKey = "YOUR_API_KEY"

$response = Invoke-RestMethod -Uri "https://api.tavily.com/status" `
    -Headers @{Authorization = "Bearer $apiKey"}

$usage = $response.usage
$percentage = $usage.percentage

if ($percentage -gt 90) {
    Write-Host "⚠️ API 使用率超过 90%: $percentage%"
}
```

**Shell (monitor_tavily_usage.sh)**:

```bash
#!/bin/bash
# Tavily API 用量监控

apiKey="YOUR_API_KEY"

# 获取 API 状态
response=$(curl -s -X GET "https://api.tavily.com/status" \
    -H "Authorization: Bearer $apiKey")

# 解析 JSON
percentage=$(echo "$response" | jq -r '.usage.percentage')

# 检查阈值
if (( $(echo "$percentage > 90" | bc -l) )); then
    echo "⚠️ API 使用率超过 90%: $percentage%"
fi
```

---

## 🛠️ 转换工具

### 自动转换（有限）

```bash
# PowerShell Core 可以运行部分 Bash 脚本
# 但不推荐依赖自动转换
```

### 手动转换步骤

1. **备份原脚本**
2. **重命名文件**: `script.ps1` → `script.sh`
3. **修改 shebang**: 添加 `#!/bin/bash`
4. **替换命令**: 按上表逐一替换
5. **测试运行**: 逐步验证功能
6. **修复问题**: 解决兼容性问题

---

## 📚 常用命令对照表

| 功能 | PowerShell | Shell |
|------|-----------|-------|
| 列表文件 | `Get-ChildItem` | `ls` |
| 复制文件 | `Copy-Item` | `cp` |
| 删除文件 | `Remove-Item` | `rm` |
| 新建目录 | `New-Item -ItemType Directory` | `mkdir` |
| 显示内容 | `Write-Host` / `echo` | `echo` |
| 读取输入 | `Read-Host` | `read` |
| 获取日期 | `Get-Date` | `date` |
| 睡眠 | `Start-Sleep` | `sleep` |
| 退出 | `exit` | `exit` |
| 获取返回值 | `$LASTEXITCODE` | `$?` |

---

## ⚠️ 注意事项

1. **路径分隔符**: Windows 用 `\`，Shell 用 `/`
2. **大小写敏感**: Shell 区分大小写
3. **引号使用**: Shell 中字符串用双引号
4. **空格处理**: Shell 对空格敏感，需要用引号包裹变量
5. **换行符**: 确保文件是 Unix 格式（LF）

```bash
# 检查换行符
file script.sh

# 如果显示 "CRLF"，需要转换
dos2unix script.sh 2>/dev/null || sed -i 's/\r$//' script.sh
```

---

## 🎓 学习资源

- **Bash 教程**: https://www.gnu.org/software/bash/manual/
- **Shell 脚本速查**: https://devhints.io/bash
- **PowerShell ↔ Bash 对照**: https://mathieubuisson.github.io/powershell-linux-bash/
