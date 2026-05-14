# AI Agent - 智能文档信息提取与表格生成系统

## 项目简介

本项目是一个基于Flask的智能文档信息提取与表格生成系统，支持从多种文档格式中提取关键信息，并自动生成销服交接表。

## 主要功能

- **支持多种文件格式**: PDF、Word、PPT、文本文件等
- **智能信息提取**: 自动从文档中提取客户信息、内部分工、项目需求等关键信息
- **自动表格生成**: 根据提取的信息自动生成销服交接表
- **Web界面操作**: 提供友好的Web界面，支持文件上传和结果下载

## 技术栈

- **后端框架**: Flask 2.0.1
- **文档处理**: python-docx, python-pptx, PyPDF2
- **Excel处理**: openpyxl
- **前端**: HTML5, CSS3, JavaScript

## 快速开始

### 环境要求

- Python 3.7+
- 安装依赖: `pip install -r requirements.txt`

### 运行项目

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务器
python app.py

# 访问地址
http://localhost:8888
```

## API接口

### 上传文件

**POST** `/upload`

上传文档文件，返回提取的信息。

### 生成表格

**POST** `/generate`

根据提供的信息生成销服交接表。

### 下载文件

**GET** `/download/<filename>`

下载生成的销服交接表。

## 项目结构

```
.
├── app.py                 # Flask应用入口
├── config.py              # 配置文件
├── file_processor.py      # 文件处理模块
├── info_extractor.py      # 信息提取模块
├── data_filler.py         # 数据填充模块
├── requirements.txt       # 依赖列表
├── templates/             # HTML模板
│   ├── index.html         # 首页
│   └── diagnose.html      # 诊断页面
├── uploads/               # 上传文件目录
└── 销服交接.xlsx          # Excel模板
```

## 使用说明

1. 打开浏览器访问 http://localhost:8888
2. 点击"选择文件"按钮，选择要处理的文档
3. 点击"上传并分析"按钮
4. 系统会自动提取文档中的关键信息
5. 可以手动修改提取的信息
6. 点击"生成交接表"按钮
7. 下载生成的销服交接表

## 支持的文件格式

- PDF (.pdf)
- Word (.docx)
- PowerPoint (.pptx)
- 文本文件 (.txt, .md, .log)
- 语音文件 (.mp3, .wav, .m4a)

## 部署方式

### 方式一：直接运行

```bash
# 克隆仓库
git clone https://github.com/DUKEOFSHADOW/ai-agent.git
cd ai-agent

# 安装依赖
pip install -r requirements.txt

# 启动服务器
python app.py

# 访问地址
http://localhost:8888
```

### 方式二：使用Docker

```bash
# 克隆仓库
git clone https://github.com/DUKEOFSHADOW/ai-agent.git
cd ai-agent

# 构建并运行Docker容器
docker-compose up -d

# 访问地址
http://localhost:8888
```

### 方式三：部署到云服务器

1. 在云服务器上安装Docker和Docker Compose
2. 克隆仓库
3. 使用Docker Compose启动应用
4. 配置反向代理（如Nginx）
5. 配置域名和HTTPS

## 许可证

MIT License
