from config import require_env
import base64
from flask import Flask, redirect, render_template, request, jsonify, session, send_from_directory, abort
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename

import os
import threading
import uuid
import io
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
import time
import json
import atexit
from celery import Celery
from celery.result import AsyncResult
import asyncio
import socket

from gevent import monkey
# Patch all to make standard libraries cooperative
# monkey.patch_all()

from gevent.pywsgi import WSGIServer
from geventwebsocket.handler import WebSocketHandler
import ssl

# Assuming ImageGenerate, ConnectSeamlessAPI, ConnectOpenAI, ConnectSDAPI, ConnectComputerVision, and ConnectAzureCognitiveServicesSpeech are modules in your project
import ImageGenerate
import ConnectSeamlessAPI
import ConnectOpenAI
import ConnectSDAPI
import ConnectComputerVision
import ConnectAzureCognitiveServicesSpeech
import AddTextToImage
import GeneratePDFwithImage

# Assuming process_text and connectOpenai are functions in the specified modules
from minigpt4 import process_text
from ImageGenerate import connectOpenai




app = Flask(__name__, static_folder='downloads')
app.secret_key = require_env("FLASK_SECRET_KEY")

# 启用 CORS 支持 # 允许来自所有来源的跨域请求
CORS(app, resources={r"/*": {"origins": "*"}})  # 启用 CORS

# # 配置 SSL 上下文，禁用 SSLv3 和 TLSv1.2 以下的版本
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)  # 仅支持 TLS
# ssl_context.options |= ssl.OP_NO_SSLv2  # 禁用 SSLv2
# ssl_context.options |= ssl.OP_NO_SSLv3  # 禁用 SSLv3
# ssl_context.options |= ssl.OP_NO_TLSv1  # 禁用 TLSv1.0
# ssl_context.options |= ssl.OP_NO_TLSv1_1  # 禁用 TLSv1.1

# 加载证书和私钥
ssl_context.load_cert_chain(certfile='ssl/server.crt', keyfile='ssl/server.key')



# 设置日志文件处理器
handler = RotatingFileHandler('app.log', maxBytes=10000, backupCount=1)
handler.setLevel(logging.INFO)

# 禁用 Flask 默认的控制台输出
logging.getLogger('werkzeug').disabled = True

# 为 Flask 应用添加日志处理器
app.logger.addHandler(handler)

socketio = SocketIO(
    app, 
    logger=False, 
    engineio_logger=False, 
    cors_allowed_origins='*', 
    async_mode='eventlet', 
    ping_interval=60, 
    ping_timeout=300
    )

# 配置 socketio 的日志处理器
socketio_logger = logging.getLogger()
socketio_logger.setLevel(logging.ERROR)
socketio_logger.addHandler(handler)

engineio_logger = logging.getLogger('engineio')
engineio_logger.setLevel(logging.ERROR)
engineio_logger.addHandler(handler)



# @app.route('/downloads/<path:filename>')
# def serve_image(filename):
#     return send_from_directory(app.static_folder, filename)


# 存储 process_text 的结果
process_text_results = {}

def generate_unique_task_id():
    return str(uuid.uuid4())




@app.route('/downloads/<filename>')
def download_file(filename):
    app.logger.info("Download image: %s", filename)
    directory = os.path.join(os.path.dirname(__file__), 'downloadImageFromSDAPI')
    try:
        return send_from_directory(directory, filename)
    except FileNotFoundError:
        return "File not found", 404
    
@app.route('/downloadsImageWithText/<filename>', methods=['GET'])
def download_ImageWithText(filename):
    directory = os.path.join(os.path.dirname(__file__), 'ImageWithText')
    try:
        return send_from_directory(directory, filename, as_attachment=True)
    except FileNotFoundError:
        abort(404)
        
@app.route('/recordings/<filename>')
def serve_recording(filename):
    directory = os.path.join(os.path.dirname(__file__), 'audio_cache')

    return send_from_directory(directory, filename, mimetype='audio/webm')


# 使用session前需要设置密码
# Set the secret key to some random bytes. Keep this really secret!

# 上传文件保存目录（请根据你的项目设置路径）
UPLOAD_IMAGE_FOLDER = os.path.join(os.path.dirname(__file__), 'uploadedImage')
app.config['UPLOAD_IMAGE_FOLDER'] = UPLOAD_IMAGE_FOLDER

UPLOAD_RECORDING_FOLDER = os.path.join(os.path.dirname(__file__), 'audio_cache')
app.config['UPLOAD_RECORDING_FOLDER'] = UPLOAD_RECORDING_FOLDER

# 允许上传的文件类型（根据需要进行调整）
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# 检查文件扩展名是否在允许的范围内
def allowed_image_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_recording_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'wav', 'mp3', 'm4a','webm'}



'''
@app.route('/')
def start():
    # 返回网页文件
    return render_template('index.html')
    
'''




# 定义上传文件的路由
@app.route('/api/upload', methods=['POST'])
def upload_file():
    # 存储结果
    results = []
    sentences = "" # 用于gpt的文字
    audio_ids = request.files.getlist('audio_ids')

    # 检查图片和录音文件是否被上传
    if 'images' not in request.files and 'audios' not in request.files:
        return jsonify({'message': 'No file part in the request'})

    # 获取所有的图片和录音文件，还有风格信息
    image_files = request.files.getlist('images')
    audio_files = request.files.getlist('audios')
    style = request.form.get('style')

    print("image_files: ", image_files)
    print("audio_files: ", audio_files)
    
    # 检查是否有文件被选中
    # 如果用户没有选择文件，浏览器会发送一个空文件字段
    if not image_files and not audio_files:
        return jsonify({'message': 'No selected files'})
    
    # 保存和处理图片文件
    for file in image_files:
        if file and allowed_image_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_IMAGE_FOLDER'], filename)
            file.save(file_path)
            # 处理图片并添加到结果列表
            image_result = ConnectComputerVision.connectImageDescribe(file_path, 'Start') # 调用图片识别函数
            sentences = sentences + '\n' + image_result

            # 测试用
            # image_result = "The image shows a tree with white flowers in the foreground and a blue sky in the background. There are no other objects in the image."

            results.append({'image': filename, 'result': image_result})
    
    print("处理好的图片信息：",results)
    
    # 保存和处理录音文件
    for i, file in enumerate(audio_files):
        msg_id = audio_ids[i] if i < len(audio_ids) else str(uuid.uuid4())  # 安全兜底
        filename = f"user_audio_{msg_id}.wav"
        file_path = os.path.join("audio_cache", filename)
        
        file.save(file_path)

        
        # 处理录音并添加到结果列表
        recording_result = ConnectAzureCognitiveServicesSpeech.recognize_speech(filename)

        sentences = sentences + '\n' + recording_result

        # test用
        # recording_result = "これは2023年の春に、鴨川のほとりを散歩していたとき撮った写真です。桜はとてもきれいでしたね。桜を見に来る人も多いでした。"
        
        results.append({'recording': filename, 'reording_result' : recording_result})

    print("处理好的图片和录音信息：",results)


    # 获取背景关键词
    background_keywords = ConnectOpenAI.extractBackgroundKeywords(sentences)
    
    # 调用gpt去问问题
    system_message = ConnectOpenAI.askQuestions(sentences)    
    
    # 调用gpt生成prompt
    optimized_prompt = ConnectOpenAI.gptGeneratePrompt(sentences, style)    

    # 这里去优化一下再返回
    return jsonify({
        'message': 'Files uploaded and processed successfully',
        'recording_result': recording_result,
        'optimized_prompt': optimized_prompt,
        'system_message' : system_message,
    })


# 生成图像的路由
# 这个函数也弃用了
@app.route('/api/generate_image', methods=['POST'])
def generate_image():
    request_data = request.get_json()
    
    # 从获取的数据中提取文本
    text = request_data['text']

    # 调用图片生成
    result = connectOpenai(text);    # 这是openai的
    # result = ConnectSDAPI.connectSD(text) # 这是stable Diffusion

    # 调用图片识别函数  并且生成这个任务的唯一ID
    task_id = generate_unique_task_id()
    print("This is task_id:",task_id)

    # 下面采用多线程，图片生成以后，后台获取关键词，前台继续执行
    # 调用 process_text 函数的线程
    def process_text_thread():
        try:
            file_name = os.path.basename(result[0])
            image_result = ConnectComputerVision.connectImageDescribe(file_name, 'Chat')
            print(f"Image processing completed for task {task_id}: {image_result}")
            process_text_results[task_id] = ('completed', image_result)
        except Exception as e:
            print(f"Image processing failed for task {task_id}: {str(e)}")
            process_text_results[task_id] = ('failed', str(e))
    
    # 创建并启动线程
    thread = threading.Thread(target=process_text_thread)
    thread.start()

    # 测试用
    # result = ['http://127.0.0.1:8080/downloads/image_20230920_135235_1.png', 'http://127.0.0.1:8080/downloads/image_20230920_135235_2.png'];

    # app.logger.info("Connect OpenAI successfully!")
    app.logger.info("Generated images:  %s", result)
    

    # 返回生成的图片URL列表
    return jsonify({"message": "Image generated successfully", "result": result, "task_id": task_id})

# 检查线程的执行情况
@app.route('/api/check_status/<task_id>', methods=['GET'])
def check_status(task_id):
    result = process_text_results.get(task_id, ('pending', None))
    print("多线程处理的结果：", result)
    # 检查 result 是否有第二个元素
    if len(result) > 1 and result[1] is not None:
        return jsonify({"status": result[0], "data": result[1]})
    else:
        return jsonify({"status": result[0], "data": "No data available yet"})


# 该函数已经弃用，现在用socket，所以里面很多内容没改
# 对话的功能
@app.route('/api/startChat', methods=['POST'])
def start_chat():

    # 存储结果
    results = []
    combined_result = ""  # 
    audio_results = ""   # 存录音内容，用于在前端显示用户说的话
 
    # 第一步，获取前面的图片的内容，用作相关性对比
    image_keywords = request.form.get('image_keywords')
    # 还有前面综合的内容
    content_data = request.form.get('content')
    # 获取整个对话的内容
    all_conversation = request.form.get('all_conversation')

    # 第二步，识别刚刚发来的录音
    audio_files = request.files.getlist('audios') # 把json里的信息提取出来
    print("传到后台的音频文件信息：", audio_files)
    # 保存和处理录音文件
    for file in audio_files:
        filename = secure_filename(file.filename)
        filename = filename + '.webm'
        file_path = os.path.join(app.config['UPLOAD_RECORDING_FOLDER'], filename)
        # print("file_path:  ", file_path)
        file.save(file_path)

        # 处理录音并添加到结果列表
        recording_result = ConnectAzureCognitiveServicesSpeech.recognize_speech(filename)
        print("录音识别结果：", recording_result)
        # test用
        # recording_result = "これは2023年の春に、鴨川のほとりを散歩していたとき撮った写真です。桜はとてもきれいでしたね。桜を見に来る人も多いでした。"
        
        # 处理无用字符
        recording_result = recording_result.replace('$', '').replace('%', '').replace('?', '').replace('⁇', '')

        # print("每一步的录音处理结果：", recording_result)

        audio_results = audio_results + recording_result + '\n\n'
    
    combined_result = content_data + '\n\n' + audio_results 

    print("识别好的对话录音信息：", audio_results)


    # 第三步，调用gpt去优化文字信息，并且生成prompt
    # 注意用的是不是测试函数，无编号是正式用的，编号1是测试用
    optimized_content, optimized_prompt = ConnectOpenAI.run_conversation(combined_result)

    # 第四步，让gpt问问题
    system_message = ConnectOpenAI.askQuestions(audio_results)

    # 第五步，检查相关程度
    flag = ConnectOpenAI.checkRelevance(audio_results)

    # 第六步，把整个对话信息整合一下
    all_conversation = all_conversation + audio_results + "\n" + system_message + "\n"

    # 这里去优化一下再返回
    return jsonify({
        'message': 'Files uploaded and processed successfully',
        'audio_results' : audio_results,
        'optimized_content': optimized_content,
        'optimized_prompt': optimized_prompt,
        'system_message': system_message,
        'flag': flag,
        'all_conversation': all_conversation
    })

# 从录音中提取背景信息
@app.route('/api/submitBackground', methods=['POST'])
def submit_background():

    # 存储结果
    results = []
    recording_result = ""

    # 识别录音
    audio_files = request.files.getlist('audios') # 把json里的信息提取出来
    # 保存和处理录音文件
    for file in audio_files:
        filename = secure_filename(file.filename)
        filename = filename + '.webm'
        file_path = os.path.join(app.config['UPLOAD_RECORDING_FOLDER'], filename)
        # print("file_path:  ", file_path)
        file.save(file_path)

        # 处理录音并添加到结果列表
        recording_result = ConnectAzureCognitiveServicesSpeech.recognize_speech(filename)

        # test用
        # recording_result = "これは2023年の春に、鴨川のほとりを散歩していたとき撮った写真です。桜はとてもきれいでしたね。桜を見に来る人も多いでした。"
        
        # 处理无用字符
        recording_result = recording_result.replace('$', '').replace('%', '').replace('?', '').replace('⁇', '')

        results.append({'audio': filename, 'result' : recording_result})

        print("识别好的对话录音信息：", recording_result)

    print("recording_result" + recording_result)
    # 调用openai去提取关键词
    background_results = ConnectOpenAI.extractBackgroundKeywords(recording_result)
    # 测试用
    # background_results = "1960 春 父母 海边"
    
    return jsonify({
        'message': 'Extract background keywords successfully!',
    })



@socketio.on('connect')
def test_connect():
    # print('Client connected')
    emit('after connect',  {'data':'Lets dance'})

@socketio.on('message')
def handle_message(message):
    # print('received message: ' + message)
    emit('response', {'data': 'Server received your message!'})

@socketio.on('disconnect')
def test_disconnect():
    print('Client disconnected')

@socketio.on('user_chat_message')
def handle_user_chat_message(data):
    text = data['text']
    style = data['style']
    
    print("Speech this time：",text)
    
    # 让AI问问题
    message_from_openai = ConnectOpenAI.askQuestions(text)

    # 获得生成新图片的prompt
    optimized_prompt = ConnectOpenAI.gptGeneratePrompt(text, style)
    
    # 检查相关程度
    flag = ConnectOpenAI.checkRelevance(text)
    # print("openai问的问题", message_from_openai)
    
    print("###本次流程结束！")
    emit('chat_result', {'text': message_from_openai, 'flag': flag, 'optimized_prompt':optimized_prompt})



@socketio.on('improve_sentences')
def improve_sentences(data):
    print("等待1秒")
    time.sleep(1)
    improved_senences_from_openai = ConnectOpenAI.improveSentences(data['text'])
    emit('improve_sentences_result', {'text': improved_senences_from_openai, 'stage':'ImproveSentences'})

        
@socketio.on('delete_image')
def delete_image(data):
    try:
        print("已储存图像：", ConnectOpenAI.image_chat_index)
        ConnectOpenAI.image_chat_index.pop(int(data['index']))
        print("已储存图像：", ConnectOpenAI.image_chat_index)
    except ValueError:
        print("Error: index could not be converted to an integer.")    
        
celery = Celery('tasks', broker='redis://localhost:6379/0')

@celery.task
def generate_image_task(prompt):
    return ConnectSDAPI.connectSD(prompt)        
        
    
@socketio.on('generate_image')
def generate_image(data):
    prompt = data['prompt']
    max_retries = 1  # 设置重试次数
    for attempt in range(max_retries):
        print(f"后台正在生成图片... 尝试 {attempt + 1}")
        # result = asyncio.run(ConnectSDAPI.connectSD(prompt))
        result = ImageGenerate.connectOpenai(prompt)
        print("图片生成结果：", result)
        
        if result :  # 如果生成成功，跳出循环
            emit('generate_image_result', {'image': result})
            return
        else:
            print(f"图片生成失败，重试 {attempt + 1} 次")
    
    
    emit('generate_image_result', {'image': result})
    


@socketio.on('finish_chat')
def finish_chat(data=None):
    print("Finish Chat! Make postcards!")
    # 调用图片和文字数据，合成明信片       
    image_chat_index = ConnectOpenAI.image_chat_index
    image_file_names = ConnectSDAPI.image_file_names
    chat_history_user = ConnectOpenAI.chat_history_user
    
    generated_files = []
    
    n, j = len(image_file_names), 0
    j = 0
    for i in range(n):
        image_path = os.path.join(os.path.dirname(__file__), 'downloadImageFromSDAPI') + os.sep + image_file_names[i]
        
        text = []
        if i < len(image_chat_index):
            while j <= image_chat_index[i]:
                if j < len(chat_history_user):  # 确保 j 不超过 chat_history_user 的长度
                    text.append(chat_history_user[j])
                j += 1
        
        output_file = AddTextToImage.add_text_to_image(image_path, text) # 把图片和文字结合在一起
        generated_files.append(output_file)
        
    print(generate_image)
    output_PDF = GeneratePDFwithImage.generate_PDF_with_image(generated_files)
    ## 因为前端已经写了读取一个列表，这里如果只返回一个PDF文件会出错，加一个列表
    output_list = []
    output_list.append(output_PDF)
    return {'files': output_list}


@socketio.on('request_tts')
def handle_request_tts(data):
     # 让当前事件立即返回
    socketio.start_background_task(process_tts_and_emit, data)
    
    text = data.get("text", "")
    msg_id = data.get("id")

    if not text or not msg_id:
        emit('tts_error', {'id': msg_id, 'error': 'Missing text or ID'})
        return
    file_path = ConnectAzureCognitiveServicesSpeech.text_to_speech(text, msg_id)

    print(text)
    if file_path and os.path.exists(file_path):
        audio_url = f"https://127.0.0.1:8080/recordings/system_audio_{msg_id}.mp3"
        emit('tts_result', {
            'id': msg_id,
            'audio_url': audio_url
        })
        print(f"[{datetime.now().isoformat()}] ✅ 语音保存并发送 URL：{audio_url}")
    else:
        emit('tts_error', {'id': msg_id, 'error': 'TTS 生成失败'})
        print(f"❌ TTS 生成失败，ID: {msg_id}")
        
        
def process_tts_and_emit(data):
    text = data.get("text", "")
    msg_id = data.get("id")

    if not text or not msg_id:
        emit('tts_error', {'id': msg_id, 'error': 'Missing text or ID'})
        return

    file_path = ConnectAzureCognitiveServicesSpeech.text_to_speech(text, msg_id)

    if file_path and os.path.exists(file_path):
        audio_url = f"https://127.0.0.1:8080/recordings/system_audio_{msg_id}.mp3"
        socketio.emit('tts_result', {
            'id': msg_id,
            'audio_url': audio_url
        })
    else:
        socketio.emit('tts_error', {'id': msg_id, 'error': 'TTS 生成失败'})        

@socketio.on('upload_chat_recording')
def upload_chat_recording(data):
    try:
        audio_b64 = data.get('audio')  # base64 string
        msg_id = data.get('audio_id')

        if not audio_b64 or not msg_id:
            emit('upload_result', {'success': False, 'error': 'Missing audio or ID'})
            return

        # 解码并保存
        audio_bytes = base64.b64decode(audio_b64)
        filename = f"user_audio_{msg_id}.webm"
        
        # 确保目录一致（Flask 路由也用的这个）
        audio_dir = os.path.join(os.getcwd(), 'audio_cache')
        os.makedirs(audio_dir, exist_ok=True)  # 保证目录存在

        file_path = os.path.join(audio_dir, filename)
        
        print("储存录音的地址：",file_path)
        with open(file_path, 'wb') as f:
            f.write(audio_bytes)

        print(f"✅ 用户录音已保存：{file_path}")
        
        # 2. 返回给前端的播放地址
        audio_url = f'https://127.0.0.1:8080/recordings/{filename}'
        emit('upload_recording_result', {'success': True, 'path': audio_url, 'id': msg_id})
    except Exception as e:
        print(f"❌ 录音上传失败: {e}")
        emit('upload_recording_result', {'success': False, 'error': str(e)})



def save_info_to_file():
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    data_to_save = {
        "chat_history_system": ConnectOpenAI.chat_history_system,
        "chat_history_user": ConnectOpenAI.chat_history_user,
        "image_prompt_history": ConnectOpenAI.image_prompt_history,
        "background_keywords": ConnectOpenAI.background_keywords,
        "check_relevance": ConnectOpenAI.check_relevance,
        "image_file_names": ConnectSDAPI.image_file_names,
        "image_chat_index" : ConnectOpenAI.image_chat_index
    }
    
    with open('text_OpenAIRunResults.txt', 'a', encoding='utf-8') as file:
        file.write(f'# Date and Time: {current_time}\n')
        file.write(json.dumps(data_to_save, indent=4, ensure_ascii=False))
        file.write('\n\n\n')
        
        
# # 配置底层 socket 选项
# sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, True)

# # Windows 平台下的 Keep-Alive 配置
# if hasattr(socket, 'SIO_KEEPALIVE_VALS'):
#     sock.ioctl(socket.SIO_KEEPALIVE_VALS, (1, 60 * 1000, 30 * 1000))  # 启用、空闲时间、间隔时间
# else:
#     print("The current platform does not support SIO_KEEPALIVE_VALS")
        
        
# 使用 atexit 以防服务器以其他方式退出
atexit.register(save_info_to_file)   

if __name__ == '__main__':
    
    # 使用调试模式来启用自动重启
    app.config['DEBUG'] = False
    app.config['TEMPLATES_AUTO_RELOAD'] = True  # 如果你使用模板引擎，也可以启用自动重载
    
    
    # 使用SocketIO来启动服务器
    try:    
        print("Server is running on https://127.0.0.1:8080")
        socketio.run(app, host='127.0.0.1', port=8080, 
                    certfile='ssl/server.crt', 
                    keyfile='ssl/server.key',
                    debug=False, use_reloader=False,
                    log_output=False,  ## 只用这行就可以让log不输出
                    )

    except Exception as e:
        logging.error(f"An error occurred: {e}")
        save_info_to_file()
        
        
