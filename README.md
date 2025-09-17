# 多模态数学应用题解答系统

一个简单易用的多模态数学应用题解答工具，支持文本和图片输入，快速获取详细解答过程。

## 🚀 项目简介

本系统是一个完整的多模态数学应用题解答解决方案，包含前端界面和后端服务。用户可以通过文本输入或图片上传的方式提交数学题目，系统会返回详细的解题过程和答案。

## 🛠 技术栈

### 后端
- Python 3
- Flask - Web框架
- PyTorch - 深度学习框架
- PIL - 图像处理

### 前端
- HTML/CSS/JavaScript
- Tailwind CSS - 样式框架
- Font Awesome - 图标库

## 📁 项目结构

```
├── app.py             # 后端主程序文件
├── requirements.txt   # Python依赖列表
├── simple.html        # 简易前端界面
├── login.html         # 登录注册页面
├── history.html       # 历史记录页面
├── start_server.bat   # Windows启动脚本
├── README_API.md      # API接口文档
├── README.md          # 项目说明文档
└── uploads/           # 上传文件存储目录
```

## 🚦 快速开始

### 后端服务启动

1. 安装依赖
```bash
pip install -r requirements.txt
```

2. 启动服务（Windows用户可直接双击start_server.bat）
```bash
python app.py
```

服务将在 http://localhost:5000 启动。

### 前端使用

直接在浏览器中打开 `simple.html` 文件即可使用前端界面。

## 💡 功能特点

- **多模态输入**：支持文本输入和图片上传两种方式
- **快速解答**：即时返回详细的解题过程和答案
- **简洁界面**：直观易用的用户界面
- **响应式设计**：适配不同屏幕尺寸的设备

## 📚 使用方法

1. 确保后端服务已启动
2. 打开前端页面（simple.html）
3. 输入数学题目文本，或上传包含数学题的图片
4. 点击"获取解答"按钮
5. 查看系统返回的解题结果

## ⚠️ 注意事项

- 目前系统使用的是模拟模型，实际使用时需要替换为真实的多模态模型
- 图片支持格式：PNG、JPG、JPEG、WebP
- 生产环境中建议关闭调试模式并使用WSGI服务器部署

## 📄 API接口

系统提供了以下主要API接口：

- `POST /solve` - 解题接口，接收题目文本和/或图片
- `GET /model/status` - 检查模型状态
- `GET /health` - 健康检查接口

详细API文档请查看 `README_API.md` 文件。