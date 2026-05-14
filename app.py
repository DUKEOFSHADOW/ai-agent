from flask import Flask, render_template, request, redirect, url_for, send_file, jsonify
import os
import tempfile
import time
from file_processor import FileProcessor
from info_extractor import InfoExtractor
from data_filler import DataFiller

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB limit

# 确保上传目录存在
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# 初始化Agent组件
file_processor = FileProcessor()
info_extractor = InfoExtractor()
template_path = 'd:\\Desktop\\Agent\\销服交接.xlsx'
data_filler = DataFiller(template_path=template_path)

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """处理文件上传"""
    if 'file' not in request.files:
        response = jsonify({'error': 'No file provided'})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    
    file = request.files['file']
    if file.filename == '':
        response = jsonify({'error': 'No file selected'})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    
    if file:
        # 保存上传的文件
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        
        try:
            print(f"文件上传成功: {file_path}")
            # 检查是否为语音文件
            file_ext = os.path.splitext(file_path)[1].lower()
            print(f"文件扩展名: {file_ext}")
            if file_ext in ['.mp3', '.wav', '.m4a']:
                # 处理语音文件
                print("处理语音文件...")
                text = file_processor.process_file(file_path)
                print(f"语音识别结果: {text}")
                
                # 清理上传的文件
                os.remove(file_path)
                
                response = jsonify({'is_speech': True, 'transcript': text})
                response.headers['Access-Control-Allow-Origin'] = '*'
                return response
            else:
                # 处理其他文件
                print("处理文本文件...")
                text = file_processor.process_file(file_path)
                try:
                    print(f"文件内容: {text[:100]}...")
                except Exception as e:
                    print("文件内容: [无法打印，包含特殊字符]")
                info = info_extractor.enhance_extraction(text)
                try:
                    print(f"提取的信息: {info}")
                except Exception as e:
                    print("提取的信息: [无法打印，包含特殊字符]")
                
                # 清理上传的文件
                os.remove(file_path)
                
                response = jsonify({'is_speech': False, 'info': info})
                response.headers['Access-Control-Allow-Origin'] = '*'
                return response
                
        except Exception as e:
            print(f"处理文件时出错: {str(e)}")
            # 清理上传的文件
            if os.path.exists(file_path):
                os.remove(file_path)
            response = jsonify({'error': str(e)})
            response.headers['Access-Control-Allow-Origin'] = '*'
            return response

@app.route('/process_transcript', methods=['POST'])
def process_transcript():
    """处理语音转录结果"""
    transcript = request.form.get('transcript')
    if not transcript:
        response = jsonify({'error': 'No transcript provided'})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    
    try:
        # 从转录文本中提取信息
        info = info_extractor.enhance_extraction(transcript)
        response = jsonify({'info': info})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    except Exception as e:
        response = jsonify({'error': str(e)})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response

@app.route('/generate', methods=['POST'])
def generate_form():
    """生成销服交接表"""
    info = request.json.get('info')
    if not info:
        response = jsonify({'error': 'No info provided'})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    
    try:
        # 创建临时输出文件
        output_file = os.path.join(app.config['UPLOAD_FOLDER'], f"销服交接_结果_{int(time.time())}.xlsx")
        
        # 填充数据
        result_path = data_filler.fill_data(info, output_file)
        
        # 返回下载链接
        response = jsonify({'download_url': url_for('download_file', filename=os.path.basename(result_path))})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    except Exception as e:
        print(f"生成销服交接表时出错: {str(e)}")
        response = jsonify({'error': str(e)})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response

@app.route('/download/<filename>')
def download_file(filename):
    """下载处理结果"""
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(file_path):
        response = send_file(file_path, as_attachment=True, download_name='销服交接_结果.xlsx')
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    else:
        print(f"文件不存在: {file_path}")
        response = jsonify({'error': 'File not found'})
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response

# 添加CORS中间件
@app.after_request
def after_request(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,PUT,DELETE,OPTIONS'
    return response

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=8888)
