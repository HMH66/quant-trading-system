@echo off
chcp 65001 >nul
echo [%date% %time%] 检查 Gateway 状态...

openclaw gateway status >nul 2>&1
if errorlevel 1 (
    echo [%date% %time%] Gateway 掉线，正在重启...
    openclaw gateway stop >nul 2>&1
    timeout /t 2 /nobreak >nul
    start /b openclaw gateway
    echo [%date% %time%] Gateway 重启完成！
    
    :: 等待5秒让 Gateway 完全启动
    timeout /t 5 /nobreak >nul
    
    :: 启动连接测试（每30分钟发送消息直到老大回复）
    echo [%date% %time%] 启动连接测试...
    start /b python C:\Users\86139\.openclaw\workspace\gateway_restart_test.py
    
) else (
    echo [%date% %time%] Gateway 运行正常
)
