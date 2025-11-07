# AI电商系统配置说明文档

## 目录
1. [项目概述](#项目概述)
2. [环境要求](#环境要求)
3. [Windows环境配置](#windows环境配置)
4. [Linux环境配置](#linux环境配置)
5. [配置文件详解](#配置文件详解)
6. [启动和运行](#启动和运行)
7. [常见问题解决](#常见问题解决)
8. [附录](#附录)

## 项目概述

### 系统架构
本项目是一个基于Flask的AI电商系统，提供智能搜索、图片识别、物流追踪、价格分析等功能。系统采用微服务架构，集成多个AI服务模块。

### 技术栈
- **后端框架**: Flask 2.3.3
- **包管理器**: uv (现代Python包管理器)
- **数据库**: SQLite 3
- **AI服务**: Google Gemini API, OpenAI API
- **图像处理**: PIL (Pillow)
- **ORM**: SQLAlchemy 2.0+


## 环境要求

### 系统要求
- **操作系统**: Windows 10/11 或 Linux (Ubuntu 18.04+, CentOS 7+)
- **Python版本**: >= 3.9
- **内存**: 最少4GB RAM (推荐8GB+)
- **存储空间**: 至少2GB可用空间
- **网络**: 稳定的互联网连接 (用于AI API调用)

### 必需软件
1. **Python 3.9+**
2. **uv包管理器** (推荐) 或 pip
3. **Git** (用于代码版本管理)
4. **SQLite3** (通常随Python安装)

## Windows环境配置

### 1. Python环境安装

#### 使用Python官方安装包 (推荐)
1. 访问 [Python官网](https://www.python.org/downloads/)
2. 下载Python 3.9或更高版本
3. 运行安装程序，**重要：勾选"Add Python to PATH"**
4. 验证安装：
   ```cmd
   python --version
   pip --version
   ```

#### 使用Windows Package Manager
```cmd
winget install Python.Python.3.11
```

### 2. uv包管理器安装

#### 使用PowerShell (推荐)
```powershell
# 使用pip安装uv
pip install uv

# 或者使用官方安装脚本
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

#### 验证uv安装
```cmd
uv --version
```

### 3. 项目设置

#### 克隆项目
```cmd
git clone <项目仓库地址>
cd <项目目录>
```

#### 创建虚拟环境并安装依赖
```cmd
# 使用uv创建虚拟环境
uv venv

# 激活虚拟环境
.venv\Scripts\activate

# 安装项目依赖
uv pip install -r requirements.txt
# 或者使用pyproject.toml
uv sync
```

### 4. 环境变量配置

#### 创建.env文件
在项目根目录创建`.env`文件：

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here-change-in-production
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=8000

# Database Configuration
DATABASE_URL=sqlite:///ecommerce.db

# Development Settings
DEVELOPMENT=True
LOG_LEVEL=INFO

# Security
SESSION_SECRET=your-session-secret-here
JWT_SECRET_KEY=your-jwt-secret-here

# API Settings
API_RATE_LIMIT=100
API_TIMEOUT=30

# Gemini API Configuration (需要申请)
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-1.5-flash
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=1024
```

#### API密钥申请
1. **Google Gemini API**:
   - 访问 [Google AI Studio](https://makersuite.google.com/app/apikey)
   - 创建新的API密钥
   - 将密钥添加到`.env`文件中的`GEMINI_API_KEY`

### 5. 数据库初始化

系统会在首次运行时自动创建SQLite数据库文件`ecommerce.db`。

### 6. Windows批处理脚本 (可选)

创建`start_windows.bat`:
```batch
@echo off
echo Starting AI E-commerce System...
.venv\Scripts\activate
uv run python app.py
pause
```




### 核心功能模块
- **自然搜索服务**: 智能产品搜索和排序
- **产品提问服务**: 可追加提问的智能问答
- **图片搜索服务**: 基于图像的产品识别
- **智能推荐服务**: 基于用户操作记录的产品推荐
- **智能生成产品描述**:
- **物流服务**: 包裹配送状态检测和追踪
- **投诉评分系统**: AI驱动的客户投诉分析
- **智能用户服务机器人**
- **价格分析服务**: 产品价格监控和分析
- **市场趋势服务**: 市场数据分析和预测
