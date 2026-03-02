@echo off
chcp 65001 >nul
echo [%date% %time%] Gateway 重启检测，启动连接测试...
start /b python C:\Users\86139\.openclaw\workspace\gateway_restart_test.py
echo [%date% %time%] 测试进程已启动，每30分钟发送一次消息直到老大回复确认