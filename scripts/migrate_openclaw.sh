#!/bin/bash
#===============================================================================
# OpenClaw 一键迁移脚本
# 用法: ./migrate_openclaw.sh [源系统]
# 示例: ./migrate_openclaw.sh windows   # 从 Windows 迁移
#        ./migrate_openclaw.sh macos    # 从 macOS 迁移
#===============================================================================

set -e  # 遇到错误立即退出

#-------------------------------------------------------------------------------
# 颜色定义
#-------------------------------------------------------------------------------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color

#-------------------------------------------------------------------------------
# 变量设置
#-------------------------------------------------------------------------------
SCRIPT_VERSION="1.0.0"
BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="openclaw_backup_${BACKUP_DATE}"
SOURCE_SYSTEM="${1:-unknown}"
OPENCLAW_HOME="$HOME/.openclaw"
WORKSPACE_HOME="$OPENCLAW_HOME/workspace"

#-------------------------------------------------------------------------------
# 日志函数
#-------------------------------------------------------------------------------
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[✅ SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[⚠️ WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[❌ ERROR]${NC} $1"
}

log_section() {
    echo ""
    echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${WHITE} $1${NC}"
    echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
}

log_step() {
    echo ""
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${WHITE} 步骤 $1: $2${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

#-------------------------------------------------------------------------------
# 检测操作系统
#-------------------------------------------------------------------------------
detect_os() {
    log_section "检测操作系统"

    if [[ "$OSTYPE" == "darwin"* ]]; then
        OS_TYPE="macos"
        log_success "检测到 macOS 系统"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS_TYPE="linux"
        log_success "检测到 Linux 系统"
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
        OS_TYPE="windows"
        log_success "检测到 Windows 系统 (Git Bash / WSL)"
    else
        log_error "不支持的操作系统: $OSTYPE"
        exit 1
    fi

    echo ""
    echo "当前系统: $OS_TYPE"
    echo "用户目录: $HOME"
    echo "OpenClaw 目录: $OPENCLAW_HOME"
}

#-------------------------------------------------------------------------------
# 检查依赖
#-------------------------------------------------------------------------------
check_dependencies() {
    log_section "检查依赖"

    local deps=("bash" "tar" "ssh" "scp" "curl" "jq")
    local missing=()

    for dep in "${deps[@]}"; do
        if command -v $dep &> /dev/null; then
            log_success "$dep 已安装"
        else
            log_warning "$dep 未安装，将尝试安装"
            missing+=($dep)
        fi
    done

    if [ ${#missing[@]} -gt 0 ]; then
        log_warning "缺少依赖: ${missing[*]}"

        if [[ "$OS_TYPE" == "macos" ]]; then
            log_info "使用 Homebrew 安装..."
            if command -v brew &> /dev/null; then
                brew install "${missing[@]}"
            else
                log_error "请先安装 Homebrew: https://brew.sh"
                exit 1
            fi
        elif [[ "$OS_TYPE" == "linux" ]]; then
            log_info "使用 apt 安装..."
            sudo apt-get update && sudo apt-get install -y "${missing[@]}"
        fi
    fi
}

#-------------------------------------------------------------------------------
# 检查 OpenClaw 是否存在
#-------------------------------------------------------------------------------
check_openclaw_installation() {
    log_section "检查 OpenClaw 安装"

    if [ -d "$OPENCLAW_HOME" ]; then
        log_success "OpenClaw 目录存在: $OPENCLAW_HOME"

        # 检查关键文件
        local key_files=(
            "$OPENCLAW_HOME/openclaw.json"
            "$OPENCLAW_HOME/workspace/MEMORY.md"
            "$OPENCLAW_HOME/workspace/USER.md"
        )

        for file in "${key_files[@]}"; do
            if [ -f "$file" ]; then
                log_success "  ✓ $(basename $file)"
            else
                log_warning "  ✗ $(basename $file) 不存在"
            fi
        done
    else
        log_warning "OpenClaw 目录不存在，将创建新目录"
    fi
}

#-------------------------------------------------------------------------------
# 数据备份
#-------------------------------------------------------------------------------
backup_data() {
    log_section "数据备份"

    log_step "1.1" "创建备份目录"
    mkdir -p "$HOME/$BACKUP_NAME"
    mkdir -p "$HOME/$BACKUP_NAME/workspace"
    mkdir -p "$HOME/$BACKUP_NAME/logs"

    log_step "1.2" "备份配置文件"
    if [ -f "$OPENCLAW_HOME/openclaw.json" ]; then
        cp "$OPENCLAW_HOME/openclaw.json" "$HOME/$BACKUP_NAME/"
        log_success "openclaw.json 已备份"
    fi

    log_step "1.3" "备份 API Keys"
    if [ -f "$OPENCLAW_HOME/agents/main/agent/auth-profiles.json" ]; then
        mkdir -p "$HOME/$BACKUP_NAME/agents/main/agent"
        cp "$OPENCLAW_HOME/agents/main/agent/auth-profiles.json" "$HOME/$BACKUP_NAME/agents/main/agent/"
        log_success "auth-profiles.json 已备份"
    fi

    log_step "1.4" "备份记忆文件"
    if [ -f "$WORKSPACE_HOME/MEMORY.md" ]; then
        cp "$WORKSPACE_HOME/MEMORY.md" "$HOME/$BACKUP_NAME/workspace/"
        log_success "MEMORY.md 已备份"
    fi

    if [ -f "$WORKSPACE_HOME/USER.md" ]; then
        cp "$WORKSPACE_HOME/USER.md" "$HOME/$BACKUP_NAME/workspace/"
        log_success "USER.md 已备份"
    fi

    # 备份每日记忆
    if [ -d "$WORKSPACE_HOME/memory" ]; then
        cp -r "$WORKSPACE_HOME/memory/"* "$HOME/$BACKUP_NAME/workspace/memory/" 2>/dev/null || true
        log_success "memory 目录已备份"
    fi

    log_step "1.5" "备份自定义工具"
    if [ -d "$WORKSPACE_HOME/tools" ]; then
        mkdir -p "$HOME/$BACKUP_NAME/workspace/tools"
        cp -r "$WORKSPACE_HOME/tools/"* "$HOME/$BACKUP_NAME/workspace/tools/" 2>/dev/null || true
        log_success "tools 目录已备份"
    fi

    log_step "1.6" "备份技能"
    if [ -d "$WORKSPACE_HOME/skills" ]; then
        mkdir -p "$HOME/$BACKUP_NAME/workspace/skills"
        cp -r "$WORKSPACE_HOME/skills/"* "$HOME/$BACKUP_NAME/workspace/skills/" 2>/dev/null || true
        log_success "skills 目录已备份"
    fi

    log_step "1.7" "备份脚本"
    if [ -d "$WORKSPACE_HOME/scripts" ]; then
        mkdir -p "$HOME/$BACKUP_NAME/workspace/scripts"
        cp -r "$WORKSPACE_HOME/scripts/"* "$HOME/$BACKUP_NAME/workspace/scripts/" 2>/dev/null || true
        log_success "scripts 目录已备份"
    fi

    log_step "1.8" "压缩备份文件"
    cd "$HOME"
    tar -czvf "${BACKUP_NAME}.tar.gz" "$BACKUP_NAME/" 2>/dev/null

    local backup_size=$(du -h "${BACKUP_NAME}.tar.gz" | cut -f1)
    log_success "备份完成: ${BACKUP_NAME}.tar.gz ($backup_size)"

    # 列出备份内容
    echo ""
    echo "备份内容:"
    find "$HOME/$BACKUP_NAME" -type f | head -20
}

#-------------------------------------------------------------------------------
# 准备目标机器
#-------------------------------------------------------------------------------
prepare_target_machine() {
    log_section "准备目标机器"

    echo "请选择目标机器类型:"
    echo "1) 同一网络 (使用 SSH)"
    echo "2) 云盘传输 (Google Drive / OneDrive / DropBox)"
    echo "3) 本地文件 (目标机器已连接)"
    echo ""

    read -p "请选择 [1-3]: " target_choice

    case $target_choice in
        1)
            read -p "请输入目标机器 IP 或主机名: " target_ip
            read -p "请输入用户名: " target_user

            log_info "测试 SSH 连接..."
            if ssh -o ConnectTimeout=5 "$target_user@$target_ip" "echo 'SSH OK'" 2>/dev/null; then
                log_success "SSH 连接成功"
                TARGET_METHOD="ssh"
                TARGET_HOST="$target_user@$target_ip"
            else
                log_error "SSH 连接失败，请检查网络或凭据"
                exit 1
            fi
            ;;
        2)
            log_info "请将备份文件 ${BACKUP_NAME}.tar.gz 上传到云盘"
            read -p "上传完成后按 Enter 继续..."
            TARGET_METHOD="cloud"
            ;;
        3)
            TARGET_METHOD="local"
            read -p "请输入目标机器上的备份文件路径: " target_path

            if [ -f "$target_path/${BACKUP_NAME}.tar.gz" ]; then
                log_success "找到备份文件"
            else
                log_error "未找到备份文件: $target_path/${BACKUP_NAME}.tar.gz"
                exit 1
            fi
            ;;
        *)
            log_error "无效选择"
            exit 1
            ;;
    esac
}

#-------------------------------------------------------------------------------
# 传输备份文件
#-------------------------------------------------------------------------------
transfer_backup() {
    log_section "传输备份文件"

    log_step "2.1" "开始传输"

    case $TARGET_METHOD in
        ssh)
            log_info "使用 SCP 传输到 $TARGET_HOST..."
            scp "${BACKUP_NAME}.tar.gz" "$TARGET_HOST:~/"
            log_success "传输完成"
            ;;
        cloud)
            log_info "请从云盘下载到目标机器"
            log_info "目标机器下载命令:"
            echo ""
            echo -e "${CYAN}  curl -L -o ~/${BACKUP_NAME}.tar.gz <云盘链接>${NC}"
            echo ""
            read -p "下载完成后按 Enter 继续..."
            ;;
        local)
            log_info "复制到目标机器..."
            cp "${BACKUP_NAME}.tar.gz" "$target_path/"
            log_success "复制完成"
            ;;
    esac
}

#-------------------------------------------------------------------------------
# 目标机器环境准备
#-------------------------------------------------------------------------------
prepare_target_environment() {
    log_section "目标机器环境准备"

    local prepare_script='
set -e

OPENCLAW_HOME="$HOME/.openclaw"
BACKUP_NAME="'"$BACKUP_NAME"'

echo "目标机器环境准备..."
echo ""

# 1. 创建目录结构
mkdir -p "$OPENCLAW_HOME"/{agents/main/agent,workspace/{memory,tools,skills,scripts},logs}

# 2. 安装 Homebrew（如果需要）
if ! command -v brew &> /dev/null; then
    echo "安装 Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# 3. 安装 OpenClaw
echo "安装 OpenClaw..."
if ! command -v openclaw &> /dev/null; then
    npm install -g openclaw
fi

# 4. 安装依赖
echo "安装依赖..."
brew install node@20 python@3.11 git wget jq 2>/dev/null || true

# 5. 安装 Python 包
echo "安装 Python 包..."
pip3 install akshare czsc tushare 2>/dev/null || true

# 6. 创建日志目录
mkdir -p "$OPENCLAW_HOME/logs"

echo ""
echo "✅ 目标机器环境准备完成"
'

    case $TARGET_METHOD in
        ssh)
            ssh -T "$TARGET_HOST" "bash -lc '$prepare_script'"
            ;;
        cloud|local)
            log_info "请在目标机器上手动执行以下命令:"
            echo ""
            echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
            echo -e "${WHITE} 以下命令在目标机器（Mac Mini）上执行：${NC}"
            echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
            echo ""
            echo "# 1. 安装 Homebrew（如果没有）"
            echo "/bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo ""
            echo "# 2. 安装 OpenClaw"
            echo "npm install -g openclaw"
            echo ""
            echo "# 3. 安装依赖"
            echo "brew install node@20 python@3.11 git wget jq"
            echo ""
            echo "# 4. 安装 Python 包"
            echo "pip3 install akshare czsc"
            echo ""
            echo "# 5. 创建目录"
            echo "mkdir -p ~/.openclaw/{agents/main/agent,workspace/{memory,tools,skills,scripts},logs}"
            echo ""
            read -p "完成后按 Enter 继续..."
            ;;
    esac
}

#-------------------------------------------------------------------------------
# 恢复数据
#-------------------------------------------------------------------------------
restore_data() {
    log_section "恢复数据"

    local restore_script='
set -e

OPENCLAW_HOME="$HOME/.openclaw"
BACKUP_NAME="'"$BACKUP_NAME"'

echo "恢复数据..."
echo ""

# 1. 解压备份
cd ~
tar -xzvf "${BACKUP_NAME}.tar.gz"

# 2. 恢复配置
if [ -f "$HOME/$BACKUP_NAME/openclaw.json" ]; then
    cp "$HOME/$BACKUP_NAME/openclaw.json" "$OPENCLAW_HOME/"
    echo "✅ openclaw.json 已恢复"
fi

# 3. 恢复 API Keys
if [ -f "$HOME/$BACKUP_NAME/agents/main/agent/auth-profiles.json" ]; then
    mkdir -p "$OPENCLAW_HOME/agents/main/agent"
    cp "$HOME/$BACKUP_NAME/agents/main/agent/auth-profiles.json" "$OPENCLAW_HOME/agents/main/agent/"
    echo "✅ auth-profiles.json 已恢复"
fi

# 4. 恢复记忆文件
if [ -f "$HOME/$BACKUP_NAME/workspace/MEMORY.md" ]; then
    cp "$HOME/$BACKUP_NAME/workspace/MEMORY.md" "$OPENCLAW_HOME/workspace/"
    echo "✅ MEMORY.md 已恢复"
fi

if [ -f "$HOME/$BACKUP_NAME/workspace/USER.md" ]; then
    cp "$HOME/$BACKUP_NAME/workspace/USER.md" "$OPENCLAW_HOME/workspace/"
    echo "✅ USER.md 已恢复"
fi

# 5. 恢复每日记忆
if [ -d "$HOME/$BACKUP_NAME/workspace/memory" ]; then
    mkdir -p "$OPENCLAW_HOME/workspace/memory"
    cp -r "$HOME/$BACKUP_NAME/workspace/memory/"* "$OPENCLAW_HOME/workspace/memory/" 2>/dev/null || true
    echo "✅ memory 目录已恢复"
fi

# 6. 恢复自定义工具
if [ -d "$HOME/$BACKUP_NAME/workspace/tools" ]; then
    mkdir -p "$OPENCLAW_HOME/workspace/tools"
    cp -r "$HOME/$BACKUP_NAME/workspace/tools/"* "$OPENCLAW_HOME/workspace/tools/" 2>/dev/null || true
    echo "✅ tools 目录已恢复"
fi

# 7. 恢复技能
if [ -d "$HOME/$BACKUP_NAME/workspace/skills" ]; then
    mkdir -p "$OPENCLAW_HOME/workspace/skills"
    cp -r "$HOME/$BACKUP_NAME/workspace/skills/"* "$OPENCLAW_HOME/workspace/skills/" 2>/dev/null || true
    echo "✅ skills 目录已恢复"
fi

# 8. 恢复脚本
if [ -d "$HOME/$BACKUP_NAME/workspace/scripts" ]; then
    mkdir -p "$OPENCLAW_HOME/workspace/scripts"
    cp -r "$HOME/$BACKUP_NAME/workspace/scripts/"* "$OPENCLAW_HOME/workspace/scripts/" 2>/dev/null || true
    echo "✅ scripts 目录已恢复"
    chmod +x "$OPENCLAW_HOME/workspace/scripts/"*.sh 2>/dev/null || true
fi

echo ""
echo "✅ 数据恢复完成"
'

    case $TARGET_METHOD in
        ssh)
            ssh -T "$TARGET_HOST" "bash -lc '$restore_script'"
            ;;
        cloud|local)
            log_info "请在目标机器（Mac Mini）上执行以下命令:"
            echo ""
            echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
            echo -e "${WHITE} 在目标机器上执行：${NC}"
            echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
            echo ""
            echo "# 1. 解压备份"
            echo "cd ~"
            echo "tar -xzvf ${BACKUP_NAME}.tar.gz"
            echo ""
            echo "# 2. 恢复数据"
            echo 'OPENCLAW_HOME="$HOME/.openclaw"'
            echo 'mkdir -p "$OPENCLAW_HOME/workspace/memory"'
            echo 'cp -r '"$BACKUP_NAME"'/workspace/* "$OPENCLAW_HOME/workspace/"'
            echo 'cp '"$BACKUP_NAME"'/openclaw.json "$OPENCLAW_HOME/" 2>/dev/null || true'
            echo 'mkdir -p "$OPENCLAW_HOME/agents/main/agent"'
            echo 'cp '"$BACKUP_NAME"'/agents/main/agent/* "$OPENCLAW_HOME/agents/main/agent/" 2>/dev/null || true'
            echo ""
            echo "# 3. 设置权限"
            echo 'chmod +x "$OPENCLAW_HOME/workspace/scripts/"*.sh 2>/dev/null || true'
            echo ""
            read -p "完成后按 Enter 继续..."
            ;;
    esac
}

#-------------------------------------------------------------------------------
# 安装技能
#-------------------------------------------------------------------------------
install_skills() {
    log_section "安装技能"

    echo "以下技能将被安装:"
    echo ""

    local skills=(
        "stock-watcher"
        "price-monitor"
        "portfolio-watcher"
        "technical-analyst"
        "tushare-base"
        "finance-news"
        "institutional-flow-tracker"
        "trading"
        "apex-trading"
        "tavily-search"
    )

    local i=1
    for skill in "${skills[@]}"; do
        echo "  $i) $skill"
        ((i++))
    done

    echo ""
    read -p "全部安装? [Y/n]: " install_all

    if [[ "$install_all" == "Y" ]] || [[ "$install_all" == "y" ]] || [[ "$install_all" == "" ]]; then
        log_info "开始安装所有技能..."

        for skill in "${skills[@]}"; do
            log_info "安装 $skill..."
            clawhub install "$skill" 2>/dev/null || log_warning "$skill 安装失败，跳过"
        done

        log_success "技能安装完成"
    else
        log_info "跳过技能安装"
    fi
}

#-------------------------------------------------------------------------------
# 配置定时任务
#-------------------------------------------------------------------------------
configure_cron() {
    log_section "配置定时任务"

    local cron_content='
# OpenClaw 定时任务
# 添加以下内容到 crontab:

# 每日 00:00 - 午夜学习任务
0 0 * * * cd ~/.openclaw && openclaw cron run --name "daily-midnight-learning" >> ~/.openclaw/logs/midnight.log 2>&1

# 每日 09:00 - 持仓报告（A股日）
0 9 * * 1-5 cd ~/.openclaw && openclaw cron run --name "daily-stock-report" >> ~/.openclaw/logs/stock_report.log 2>&1

# 每日 10:00 - 热点推送
0 10 * * * cd ~/.openclaw && openclaw cron run --name "daily-hot-topics" >> ~/.openclaw/logs/hot_topics.log 2>&1

# 每日 14:00 - 午后指南（A股日）
0 14 * * 1-5 cd ~/.openclaw && openclaw cron run --name "daily-afternoon-trading-guide" >> ~/.openclaw/logs/trading_guide.log 2>&1

# 每日 23:00 - 问题回顾
0 23 * * * cd ~/.openclaw && openclaw cron run --name "daily-problem-review-and-fix" >> ~/.openclaw/logs/problem_review.log 2>&1

# 每 5 小时 - 增量学习
0 */5 * * * cd ~/.openclaw && openclaw cron run --name "memory-incremental-learning" >> ~/.openclaw/logs/incremental.log 2>&1
'

    echo "请在目标机器上执行以下命令添加定时任务:"
    echo ""
    echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
    echo -e "${WHITE} 在目标机器上执行：${NC}"
    echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
    echo ""
    echo "# 1. 编辑 crontab"
    echo "crontab -e"
    echo ""
    echo "# 2. 添加以下内容:"
    echo "$cron_content"
    echo ""
    read -p "完成后按 Enter 继续..."
}

#-------------------------------------------------------------------------------
# 验证迁移
#-------------------------------------------------------------------------------
verify_migration() {
    log_section "验证迁移"

    local verify_script='
set -e

OPENCLAW_HOME="$HOME/.openclaw"

echo "验证迁移结果..."
echo ""

# 1. 检查目录结构
echo "1. 检查目录结构:"
for dir in agents/main/agent workspace workspace/memory workspace/tools workspace/skills workspace/scripts logs; do
    if [ -d "$OPENCLAW_HOME/$dir" ]; then
        echo "  ✅ $dir"
    else
        echo "  ❌ $dir 不存在"
    fi
done

echo ""

# 2. 检查关键文件
echo "2. 检查关键文件:"
for file in openclaw.json agents/main/agent/auth-profiles.json workspace/MEMORY.md workspace/USER.md; do
    if [ -f "$OPENCLAW_HOME/$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file 不存在"
    fi
done

echo ""

# 3. 检查 OpenClaw
echo "3. 检查 OpenClaw:"
if command -v openclaw &> /dev/null; then
    echo "  ✅ OpenClaw CLI 已安装"
    openclaw --version
else
    echo "  ❌ OpenClaw CLI 未安装"
fi

echo ""

# 4. 检查定时任务
echo "4. 检查定时任务:"
crontab -l 2>/dev/null | grep -q "openclaw" && echo "  ✅ 定时任务已配置" || echo "  ⚠️ 定时任务未配置"

echo ""
echo "✅ 验证完成"
'

    case $TARGET_METHOD in
        ssh)
            ssh -T "$TARGET_HOST" "bash -lc '$verify_script'"
            ;;
        cloud|local)
            log_info "请在目标机器上手动验证:"
            echo ""
            echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
            echo -e "${WHITE} 在目标机器上执行：${NC}"
            echo -e "${CYAN}───────────────────────────────────────────────────────${NC}"
            echo ""
            echo "openclaw --version"
            echo "crontab -l | grep openclaw"
            echo "ls -la ~/.openclaw/"
            echo "cat ~/.openclaw/workspace/MEMORY.md | head -20"
            echo ""
            read -p "验证完成后按 Enter 继续..."
            ;;
    esac
}

#-------------------------------------------------------------------------------
# 清理
#-------------------------------------------------------------------------------
cleanup() {
    log_section "清理"

    log_step "9.1" "删除临时文件"
    rm -rf "$HOME/$BACKUP_NAME"
    log_success "临时文件已删除"

    log_step "9.2" "保留备份"
    log_info "备份文件保留: ${BACKUP_NAME}.tar.gz"
    log_info "位置: $HOME/${BACKUP_NAME}.tar.gz"
}

#-------------------------------------------------------------------------------
# 生成报告
#-------------------------------------------------------------------------------
generate_report() {
    log_section "迁移报告"

    local report_file="$HOME/migration_report_${BACKUP_DATE}.txt"

    cat > "$report_file" << EOF
================================================================================
OpenClaw 迁移报告
================================================================================
日期: $(date)
源系统: $OS_TYPE
备份名称: $BACKUP_NAME
备份大小: $(du -h "${BACKUP_NAME}.tar.gz" | cut -f1)
--------------------------------------------------------------------------------

已迁移的内容:
✓ openclaw.json（配置文件）
✓ auth-profiles.json（API Keys）
✓ MEMORY.md（长期记忆）
✓ USER.md（用户信息）
✓ memory/*.md（每日记忆）
✓ tools/*（自定义工具）
✓ skills/*（自定义技能）
✓ scripts/*（脚本文件）
--------------------------------------------------------------------------------

需要手动执行的操作:
1. 安装 OpenClaw: npm install -g openclaw
2. 安装技能: clawhub install <skill-name>
3. 配置定时任务: 编辑 crontab 添加定时任务
4. 测试功能: 手动触发各任务验证

回滚方法:
1. 删除 ~/.openclaw/*
2. 从 ${BACKUP_NAME}.tar.gz 恢复数据
3. 重启 Gateway: openclaw gateway restart

================================================================================
EOF

    log_success "报告已生成: $report_file"
    echo ""
    echo "报告位置: $report_file"
}

#-------------------------------------------------------------------------------
# 显示使用说明
#-------------------------------------------------------------------------------
show_usage() {
    cat << EOF
用法: $0 [选项]

选项:
    --backup-only    仅创建备份，不传输
    --restore-only   仅恢复数据（需要备份文件在 ~/${BACKUP_NAME}.tar.gz）
    --verify-only    仅验证迁移结果
    --help, -h       显示此帮助信息

示例:
    $0                   # 完整迁移流程
    $0 --backup-only    # 仅创建备份
    $0 --restore-only   # 仅恢复数据

注意事项:
1. 确保目标机器已安装 Homebrew
2. 确保 SSH 连接正常（或使用云盘传输）
3. 确保有足够的磁盘空间
4. 建议在低峰期执行迁移
EOF
}

#-------------------------------------------------------------------------------
# 主程序
#-------------------------------------------------------------------------------
main() {
    echo ""
    echo -e "${CYAN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║${NC}                                                               ${CYAN}║${NC}"
    echo -e "${CYAN}║${NC}          🖥️  OpenClaw 一键迁移脚本 v${SCRIPT_VERSION}                ${CYAN}║${NC}"
    echo -e "${CYAN}║${NC}                                                               ${CYAN}║${NC}"
    echo -e "${CYAN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    echo ""

    # 解析参数
    case "${1:-}" in
        --help|-h)
            show_usage
            exit 0
            ;;
        --backup-only)
            detect_os
            check_dependencies
            check_openclaw_installation
            backup_data
            generate_report
            exit 0
            ;;
        --restore-only)
            detect_os
            prepare_target_environment
            restore_data
            verify_migration
            exit 0
            ;;
        --verify-only)
            verify_migration
            exit 0
            ;;
    esac

    # 完整迁移流程
    detect_os
    check_dependencies
    check_openclaw_installation
    backup_data
    prepare_target_machine
    transfer_backup
    prepare_target_environment
    restore_data
    configure_cron
    verify_migration
    cleanup
    generate_report

    log_section "迁移完成！🎉"

    echo "下一步:"
    echo "1. 在目标机器上启动 OpenClaw Gateway"
    echo "2. 测试各项功能是否正常"
    echo "3. 如有问题，从备份恢复"
    echo ""
    echo "备份文件位置: $HOME/${BACKUP_NAME}.tar.gz"
    echo "报告文件位置: $HOME/migration_report_${BACKUP_DATE}.txt"
    echo ""
    log_success "迁移完成！祝您使用愉快！"
}

# 执行主程序
main "$@"

