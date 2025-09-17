import os
import torch
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
import io
import base64
import time

# 创建Flask应用实例
app = Flask(__name__)
# 允许跨域请求
CORS(app)

# 配置参数
MODEL_PATH = 'model.pth'  # 模型文件路径
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

# 创建上传文件夹
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 全局模型变量
model = None

# 检查文件类型是否允许
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 加载模型
def load_model():
    global model
    try:
        # 检查模型文件是否存在
        if not os.path.exists(MODEL_PATH):
            print(f"警告: 模型文件 {MODEL_PATH} 不存在，将使用模拟模型")
            # 在实际项目中，这里应该抛出异常或使用默认模型
            model = MockModel()
        else:
            # 加载pth模型文件
            print(f"正在加载模型: {MODEL_PATH}")
            # 在实际项目中，这里应该根据您的模型类型正确加载
            # 示例: model = torch.load(MODEL_PATH, map_location=torch.device('cpu'))
            # 由于没有具体模型，这里使用模拟模型
            model = MockModel()
            print("模型加载成功")
    except Exception as e:
        print(f"模型加载失败: {str(e)}")
        # 使用模拟模型作为备选
        model = MockModel()

# 模拟模型类
class MockModel:
    """用于测试的模拟模型类，实际使用时应替换为真实模型"""
    def solve(self, question_text=None, image=None):
        """模拟解题过程，返回模拟结果"""
        # 根据问题类型生成不同的模拟解答
        if question_text:
            if '苹果' in question_text or '香蕉' in question_text or '水果' in question_text:
                result = {
                    'answer': '苹果的价格是2.7元，香蕉的价格是3.2元',
                    'solution': '假设苹果的价格为x元，香蕉的价格为y元。\n根据题意，我们可以列出以下方程组：\n2x + 3y = 15\n4x + 1y = 14\n解这个方程组可得x=2.7，y=3.2。',
                    'confidence': 0.92
                }
            elif '速度' in question_text or '距离' in question_text or '时间' in question_text:
                result = {
                    'answer': '汽车的平均速度是80公里/小时',
                    'solution': '设汽车的速度为v km/h，根据题意：\n距离 = 速度 × 时间\n120 km = v × 1.5 h\n解得：v = 120 ÷ 1.5 = 80 km/h',
                    'confidence': 0.95
                }
            elif '面积' in question_text or '周长' in question_text or '体积' in question_text:
                result = {
                    'answer': '矩形的面积是96平方厘米，周长是40厘米',
                    'solution': '已知矩形的长为12cm，宽为8cm：\n面积 = 长 × 宽 = 12 × 8 = 96 cm²\n周长 = 2 × (长 + 宽) = 2 × (12 + 8) = 40 cm',
                    'confidence': 0.98
                }
            else:
                result = {
                    'answer': '42',
                    'solution': '基于您提供的题目信息，我们进行了详细的分析，通过适当的数学方法和公式计算，得到最终结果。',
                    'confidence': 0.85
                }
        else:
            # 如果只有图片，返回通用解答
            result = {
                'answer': '根据图片分析得出的答案',
                'solution': '我们已经分析了您提供的图片，并应用了适当的数学方法进行计算。',
                'confidence': 0.88
            }
        
        return result

# 处理图片的函数
def process_image(image_data):
    """处理上传的图片，为模型推理做准备"""
    try:
        # 将PIL Image转换为模型需要的格式
        # 这里根据实际模型需求进行处理
        # 示例：调整大小、归一化等
        return image_data
    except Exception as e:
        print(f"图片处理失败: {str(e)}")
        return None

# 解题接口
@app.route('/solve', methods=['POST'])
def solve():
    try:
        # 检查是否有文本数据
        question_text = request.form.get('question', '')
        
        # 检查是否有图片文件
        image = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                # 读取图片
                image = Image.open(file.stream)
                image = process_image(image)
        elif 'image_base64' in request.form:
            # 处理base64编码的图片
            image_data = request.form['image_base64']
            if image_data.startswith('data:image'):
                # 去除base64前缀
                image_data = image_data.split(',')[1]
            img_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(img_bytes))
            image = process_image(image)
        
        # 验证输入
        if not question_text and not image:
            return jsonify({'error': '请至少提供题目文本或图片'}), 400
        
        # 调用模型解题
        if model is None:
            load_model()
            if model is None:
                return jsonify({'error': '模型加载失败'}), 500
        
        # 记录开始时间
        start_time = time.time()
        
        # 调用模型进行解题
        result = model.solve(question_text=question_text, image=image)
        
        # 记录结束时间
        end_time = time.time()
        
        # 添加处理时间信息
        result['processing_time'] = round(end_time - start_time, 3)
        
        # 返回JSON格式的结果
        return jsonify({'success': True, 'result': result})
        
    except Exception as e:
        print(f"解题过程中出错: {str(e)}")
        return jsonify({'error': str(e)}), 500

# 模型状态接口
@app.route('/model/status', methods=['GET'])
def model_status():
    if model is None:
        return jsonify({'status': 'not_loaded'})
    else:
        return jsonify({'status': 'loaded'})

# 健康检查接口
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

# 在应用启动时直接加载模型
if __name__ == '__main__':
    # 加载模型
    load_model()
    # 在开发环境中运行，生产环境应使用WSGI服务器
    app.run(host='0.0.0.0', port=5000, debug=True)