# 多模态数学应用题解答系统 API 文档

## 后端服务概述

这是一个基于Flask的Python后端服务，用于接收数学应用题的文本描述和图片，使用PTH模型文件进行解题，并返回详细的解答结果。

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动服务

```bash
python app.py
```

服务将在 http://localhost:5000 启动。

## API 接口

### 1. 解题接口

```
POST /solve
```

该接口用于接收题目文本和/或图片，返回解题结果。

#### 请求参数

可以通过以下两种方式提交请求：

**方式1: 表单数据**

- `question` (可选): 题目文本描述
- `image` (可选): 题目图片文件 (支持png, jpg, jpeg, webp格式)

**方式2: 包含Base64图片**

- `question` (可选): 题目文本描述
- `image_base64` (可选): Base64编码的图片数据

> **注意**: 至少需要提供`question`或`image`/`image_base64`中的一项。

#### 响应格式

成功响应:

```json
{
  "success": true,
  "result": {
    "answer": "答案文本",
    "solution": "详细解答过程",
    "confidence": 0.95,
    "processing_time": 0.25
  }
}
```

失败响应:

```json
{
  "error": "错误信息"
}
```

#### 示例请求 (使用curl)

仅文本请求:

```bash
curl -X POST http://localhost:5000/solve -F "question=一个苹果2元，买3个苹果需要多少钱？"
```

带图片请求:

```bash
curl -X POST http://localhost:5000/solve -F "image=@path/to/question.jpg"
```

### 2. 模型状态接口

```
GET /model/status
```

该接口用于检查模型是否已加载。

#### 响应格式

```json
{
  "status": "loaded"  // 或 "not_loaded"
}
```

### 3. 健康检查接口

```
GET /health
```

该接口用于检查服务是否正常运行。

#### 响应格式

```json
{
  "status": "healthy"
}
```

## 前端集成说明

要将前端simple.html与后端服务集成，需要修改JavaScript部分的代码，将模拟解答替换为实际的API调用。

以下是修改示例：

```javascript
// 处理求解按钮点击
solveBtn.addEventListener('click', function() {
  // 验证输入
  const questionText = question.value.trim();
  const hasImage = imagePreview.style.display === 'block';
  
  if (!questionText && !hasImage) {
    // 抖动动画
    question.classList.add('border-red-500');
    imageUpload.classList.add('border-red-500');
    
    setTimeout(() => {
      question.classList.remove('border-red-500');
      imageUpload.classList.remove('border-red-500');
    }, 1500);
    
    return;
  }
  
  // 显示加载动画
  loadingModal.classList.remove('hidden');
  loadingModal.classList.add('flex');
  
  // 创建FormData对象
  const formData = new FormData();
  formData.append('question', questionText);
  
  // 如果有图片，添加图片数据
  if (hasImage) {
    // 如果imageInput中有文件，直接使用
    if (imageInput.files && imageInput.files[0]) {
      formData.append('image', imageInput.files[0]);
    } else {
      // 否则从预览图获取base64数据
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      const img = document.getElementById('image-preview');
      canvas.width = img.width;
      canvas.height = img.height;
      ctx.drawImage(img, 0, 0);
      const base64Image = canvas.toDataURL('image/png');
      formData.append('image_base64', base64Image);
    }
  }
  
  // 发送API请求
  fetch('http://localhost:5000/solve', {
    method: 'POST',
    body: formData
  })
  .then(response => response.json())
  .then(data => {
    // 隐藏加载动画
    loadingModal.classList.add('hidden');
    loadingModal.classList.remove('flex');
    
    if (data.success) {
      // 格式化解答结果为HTML
      const result = data.result;
      const solutionHtml = `
        <div class="bg-indigo-50 rounded-lg p-4 border border-indigo-100">
          <h3 class="font-semibold text-indigo-800 mb-2">数学问题解答</h3>
          <div class="bg-white rounded p-3 my-2 border-l-4 border-indigo-500">
            <p>${result.solution.replace(/\n/g, '</p><p>')}</p>
          </div>
          <div class="mt-3 flex items-center justify-between bg-white p-3 rounded-lg border border-gray-200">
            <span class="font-medium text-gray-700">最终答案</span>
            <span class="bg-indigo-100 text-indigo-800 px-3 py-1 rounded-full text-sm font-medium">${result.answer}</span>
          </div>
          <div class="mt-3 flex items-center text-sm text-gray-600">
            <span class="mr-2">置信度:</span>
            <div class="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
              <div class="h-full bg-indigo-500 rounded-full" style="width: ${Math.round(result.confidence * 100)}%"></div>
            </div>
            <span class="ml-2">${Math.round(result.confidence * 100)}%</span>
          </div>
        </div>
      `;
      
      // 更新结果显示
      resultContent.innerHTML = `
        <div class="opacity-0 transition-opacity duration-500" id="animated-result">
          <div class="space-y-4">
            ${solutionHtml}
          </div>
        </div>
      `;
      
      // 添加淡入动画
      setTimeout(() => {
        document.getElementById('animated-result').classList.remove('opacity-0');
        document.getElementById('animated-result').classList.add('opacity-100');
      }, 10);
      
      // 保存到历史记录
      saveToHistory(questionText, solutionHtml);
    } else {
      // 显示错误信息
      resultContent.innerHTML = `
        <div class="bg-red-50 rounded-lg p-4 border border-red-100">
          <h3 class="font-semibold text-red-800 mb-2">处理失败</h3>
          <p>${data.error || '处理请求时发生错误'}</p>
        </div>
      `;
    }
  })
  .catch(error => {
    // 隐藏加载动画
    loadingModal.classList.add('hidden');
    loadingModal.classList.remove('flex');
    
    // 显示错误信息
    resultContent.innerHTML = `
      <div class="bg-red-50 rounded-lg p-4 border border-red-100">
        <h3 class="font-semibold text-red-800 mb-2">连接失败</h3>
        <p>无法连接到服务器，请检查网络连接或稍后再试。</p>
      </div>
    `;
    
    console.error('API请求错误:', error);
  });
});
```

## 模型说明

目前，后端服务使用的是模拟模型（MockModel）来生成解题结果。在实际应用中，您需要：

1. 将您的PTH模型文件放置在与app.py相同的目录下，并命名为`model.pth`
2. 修改`app.py`文件中的`load_model()`函数，按照您的模型类型正确加载模型
3. 修改模型的推理逻辑，以适应您的具体需求

## 注意事项

1. 本服务仅作为示例，生产环境中应使用WSGI服务器（如Gunicorn或uWSGI）部署
2. 生产环境中应关闭debug模式
3. 建议添加适当的身份验证和请求频率限制机制
4. 对于大量请求，考虑使用异步处理或负载均衡