#!/bin/bash

# Flask API服务器停止脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目配置
PROJECT_NAME="Flask API"
PID_FILE="flask_server.pid"
LOG_FILE="flask_server.log"
HOST="0.0.0.0"
PORT=10010

# 打印带颜色的消息
print_message() {
    local color=$1
    local message=$2
    echo -e "${color}[$(date '+%Y-%m-%d %H:%M:%S')] ${message}${NC}"
}

# 检查PID文件是否存在
check_pid_file() {
    if [ ! -f "$PID_FILE" ]; then
        print_message $YELLOW "⚠️  PID文件不存在: $PID_FILE"
        return 1
    fi
    return 0
}

# 检查进程是否运行
check_process() {
    local pid=$1
    if kill -0 $pid 2>/dev/null; then
        return 0
    else
        return 1
    fi
}

# 优雅停止服务器
stop_server() {
    print_message $BLUE "🛑 正在停止 $PROJECT_NAME 服务器..."

    # 检查PID文件
    if ! check_pid_file; then
        print_message $YELLOW "💡 尝试按端口查找进程..."

        # 按端口查找进程
        local pids=$(lsof -ti:$PORT 2>/dev/null || true)
        if [ -n "$pids" ]; then
            print_message $BLUE "🔍 找到端口 $PORT 上的进程: $pids"
            for pid in $pids; do
                if check_process $pid; then
                    print_message $BLUE "🔄 优雅停止进程 $pid..."
                    kill -TERM $pid
                    sleep 2

                    # 如果进程仍在运行，强制杀死
                    if check_process $pid; then
                        print_message $YELLOW "⚠️  进程未响应，强制停止..."
                        kill -KILL $pid 2>/dev/null || true
                    fi
                fi
            done
            print_message $GREEN "✅ 服务器已停止"
        else
            print_message $GREEN "✅ 没有运行的服务器进程"
        fi
        return
    fi

    # 读取PID
    local pid=$(cat $PID_FILE)
    print_message $BLUE "📋 读取PID: $pid"

    # 检查进程是否存在
    if ! check_process $pid; then
        print_message $YELLOW "⚠️  进程 $pid 不存在"
        print_message $BLUE "🗑️  删除PID文件"
        rm -f $PID_FILE
        return
    fi

    # 发送TERM信号优雅停止
    print_message $BLUE "🔄 发送TERM信号，优雅停止进程 $pid..."
    kill -TERM $pid

    # 等待进程停止
    local wait_time=0
    local max_wait=10

    while [ $wait_time -lt $max_wait ] && check_process $pid; do
        sleep 1
        wait_time=$((wait_time + 1))
        print_message $BLUE "⏳ 等待进程停止... ($wait_time/$max_wait)"
    done

    # 检查进程是否已停止
    if check_process $pid; then
        print_message $YELLOW "⚠️  进程未响应TERM信号，发送KILL信号..."
        kill -KILL $pid 2>/dev/null || true
        sleep 1
    fi

    # 检查最终状态
    if check_process $pid; then
        print_message $RED "❌ 无法停止进程 $pid"
        exit 1
    else
        print_message $GREEN "✅ $PROJECT_NAME 服务器已成功停止"
    fi

    # 清理PID文件
    rm -f $PID_FILE
}

# 强制停止所有相关进程
force_stop() {
    print_message $RED "🔥 强制停止所有Flask相关进程..."

    # 杀死端口上的所有进程
    local pids=$(lsof -ti:$PORT 2>/dev/null || true)
    if [ -n "$pids" ]; then
        print_message $BLUE "🔍 找到端口 $PORT 上的进程: $pids"
        echo $pids | xargs kill -9 2>/dev/null || true
    fi

    # 查找所有gunicorn进程
    local gunicorn_pids=$(pgrep -f "gunicorn.*app:app" 2>/dev/null || true)
    if [ -n "$gunicorn_pids" ]; then
        print_message $BLUE "🔍 找到gunicorn进程: $gunicorn_pids"
        echo $gunicorn_pids | xargs kill -9 2>/dev/null || true
    fi

    # 清理PID文件
    rm -f $PID_FILE

    print_message $GREEN "✅ 所有相关进程已强制停止"
}

# 显示服务器状态
show_status() {
    print_message $BLUE "📊 检查 $PROJECT_NAME 服务器状态..."

    # 检查PID文件
    if check_pid_file; then
        local pid=$(cat $PID_FILE)
        print_message $BLUE "📋 PID文件存在: $pid"

        if check_process $pid; then
            print_message $GREEN "✅ 服务器正在运行 (PID: $pid)"

            # 显示进程信息
            if command -v ps >/dev/null 2>&1; then
                ps -p $pid -o pid,ppid,cmd,etime,pcpu,pmem || true
            fi
        else
            print_message $RED "❌ PID文件存在但进程不运行"
            print_message $BLUE "🗑️  建议删除PID文件"
        fi
    else
        print_message $YELLOW "⚠️  PID文件不存在"
    fi

    # 检查端口占用
    local port_pids=$(lsof -ti:$PORT 2>/dev/null || true)
    if [ -n "$port_pids" ]; then
        print_message $BLUE "🌐 端口 $PORT 被以下进程占用:"
        lsof -i:$PORT 2>/dev/null || true
    else
        print_message $GREEN "✅ 端口 $PORT 未被占用"
    fi
}

# 显示帮助信息
show_help() {
    echo -e "${BLUE}Flask API 服务器停止脚本${NC}"
    echo ""
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  stop       停止服务器 (默认)"
    echo "  force      强制停止所有相关进程"
    echo "  status     显示服务器状态"
    echo "  help       显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 stop"
    echo "  $0 force"
    echo "  $0 status"
    echo "  $0"
}

# 主函数
main() {
    case "${1:-stop}" in
        "stop")
            stop_server
            ;;
        "force")
            force_stop
            ;;
        "status")
            show_status
            ;;
        "help"|"-h"|"--help")
            show_help
            ;;
        *)
            print_message $RED "❌ 未知选项: $1"
            show_help
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"