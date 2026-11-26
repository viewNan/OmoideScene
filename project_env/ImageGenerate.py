from config import require_env
import os
import json
from datetime import datetime
import requests
import ConnectOpenAI
from openai import OpenAI
import base64


client = OpenAI(api_key=require_env("OPENAI_API_KEY"))

image_file_names = []
# Transcript ranges are [start, end); None means the scene is still current.
image_chat_ranges = {}


def register_image(file_name, chat_start):
    if image_file_names:
        previous = image_chat_ranges[image_file_names[-1]]
        if previous[1] is None:
            previous[1] = chat_start
    image_file_names.append(file_name)
    image_chat_ranges[file_name] = [chat_start, None]


def discard_image(file_name):
    image_file_names.remove(file_name)
    del image_chat_ranges[file_name]


def image_captions():
    history = ConnectOpenAI.chat_history_user
    cards = []
    for name in image_file_names:
        start, end = image_chat_ranges[name]
        cards.append((name, history[start:end]))
    return cards



  # "image_20240806_154825_-8618025534061019171.png",
  # "image_20240806_155012_-5266416694317645558.png",
  # "image_20240806_155313_6530059198701866190.png",


def imageGenerate(textData):
    # 图片生成
    response = client.images.generate(
        model="dall-e-3",
        prompt = textData,
        n = 1,
        size = "1792x1024",
        quality="standard"
    )
    return response



def connectOpenai(textData, chat_start=None):

    
    # print("style:", style)

    if chat_start is None:
        chat_start = 0 if not image_file_names else max(0, len(ConnectOpenAI.chat_history_user) - 1)
    if type(chat_start) is not int or not 0 <= chat_start <= len(ConnectOpenAI.chat_history_user):
        raise ValueError("Invalid transcript start for generated image")

    negative_prompt = "(hands), text, sketch, extra legs, (forehead mark)"

    textData = "Description: " + textData + "\nNegative prompt: " + negative_prompt

    # Keep the complete prompt, including its style constraints.
    
    response = imageGenerate(textData)
    # print(response)

    # 存response的内容
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    # 将数据写入文件
    with open('urls_file.txt', 'a') as file:
        file.write(f'# Date and Time: {current_time}\n')
        file.write(json.dumps(response.model_dump(), indent=4))
        file.write('\n\n')

    download_dir = os.path.join(os.path.dirname(__file__), "downloadImageFromSDAPI")
    os.makedirs(download_dir, exist_ok=True)
    file_names = []
    for i, item in enumerate(response.data):
        file_name = f'image_{current_time}_{i+1}.png'

        image_url = item.url  # ← 从 response 中取出图片 URL

        # 下载图片内容
        res = requests.get(image_url, timeout=60)
        if res.status_code == 200:
            with open(os.path.join(download_dir, file_name), 'wb') as file:
                file.write(res.content)
        else:
            print(f"图片下载失败: {image_url}，状态码: {res.status_code}")
            continue

        register_image(file_name, chat_start)

        # 构造本地可访问路径
        file_names.append(f'https://127.0.0.1:8080/downloads/{file_name}')

    print("连接openai图片生成成功")
    return file_names


