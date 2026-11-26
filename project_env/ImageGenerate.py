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


  # "image_20240806_154825_-8618025534061019171.png",
  # "image_20240806_155012_-5266416694317645558.png",
  # "image_20240806_155313_6530059198701866190.png",


def imageGenerate(textData):
    textData = "flower"
    # 图片生成
    response = client.images.generate(
        model="dall-e-3",
        prompt = textData,
        n = 1,
        size = "1792x1024",
        quality="standard"
    )
    return response



def connectOpenai(textData):

    
    # print("style:", style)

    negative_prompt = "(hands), text, sketch, extra legs, (forehead mark)"

    textData = "Description: " + textData + "\nNegative prompt: " + negative_prompt

    if len(textData) > 1000:
        textData = textData[:1000]
    
    response = imageGenerate(textData)
    # print(response)

    # 存response的内容
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    # 将数据写入文件
    with open('urls_file.txt', 'a') as file:
        file.write(f'# Date and Time: {current_time}\n')
        file.write(json.dumps(response.model_dump(), indent=4))
        file.write('\n\n')

    file_names = []
    for i, item in enumerate(response.data):
        file_name = f'image_{current_time}_{i+1}.png'
        image_file_names.append(file_name)

        image_url = item.url  # ← 从 response 中取出图片 URL

        # 下载图片内容
        res = requests.get(image_url)
        if res.status_code == 200:
            with open(f'downloadImageFromSDAPI/{file_name}', 'wb') as file:
                file.write(res.content)
        else:
            print(f"图片下载失败: {image_url}，状态码: {res.status_code}")
            continue

        # 构造本地可访问路径
        file_names.append(f'https://127.0.0.1:8080/downloads/{file_name}')

    print("连接openai图片生成成功")
    return file_names


