@echo off
chcp 65001 >nul
echo [%date% %time%] 正在检查模型状态...
py C:\Users\86139\.openclaw\workspace\model_monitor.py
echo [%date% %time%] 检查完成