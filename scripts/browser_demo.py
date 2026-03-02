# OpenClaw 浏览器自动化示例脚本

# 1. 启动浏览器并打开网页
browser action=open profile=openclaw targetUrl=https://www.douyin.com/

# 2. 等待加载后截图
browser action=snapshot profile=openclaw targetId=<上一步返回的targetId>

# 3. 搜索视频（示例）
# browser action=act profile=openclaw targetId=<targetId> request={"kind":"click","ref":"搜索按钮ref"}

# 4. 关闭浏览器
# browser action=stop profile=openclaw
