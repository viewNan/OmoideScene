from config import require_env
from datetime import datetime
import requests
import json
import os
import ConnectOpenAI
import time
import uuid
import asyncio

from ImageGenerate import image_file_names, register_image


  # "image_20240904_104327_-8043057579096182087.png",
  # "image_20240904_104706_-4320272158245508743.png",
  # "image_20240904_104851_-9131765301927331771.png"


async def connectSD(prompt):
  chat_start = 0 if not image_file_names else max(0, len(ConnectOpenAI.chat_history_user) - 1)
  try:
  # return "http://127.0.0.1:8080/downloads/image_20240802_150041_-8401261965223452493.png"
    
    
    url = require_env('SD_API_URL')
    apikey = require_env('SD_API_KEY')
    track_id = str(uuid.uuid4())  # 生成唯一的 track_id

    payload = json.dumps({
      "key": apikey,
      "prompt": prompt,
      "negative_prompt": "painting, extra fingers, mutated hands, poorly drawn hands, poorly drawn face, deformed, ugly, blurry, bad anatomy, bad proportions, extra limbs, cloned face, skinny, glitchy, double torso, extra arms, extra hands, mangled fingers, missing lips, ugly face, distorted face, extra legs, anime",
      "width": "512",
      "height": "512",
      "samples": "1",
      "num_inference_steps": "20",
      "enhance_prompt": False,
      "instant_response": False,
      "safety_checker": True,
      "seed": None,
      "guidance_scale": 7.5,
      "webhook": None,
      "track_id": track_id
    })

    headers = {
      'Content-Type': 'application/json'
    }
    
    # 储存prompt
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    # 将数据写入文件
    with open('SD_output.txt', 'a') as file:
        file.write(f'# Date and Time: {current_time}\n* Prompt:')
        file.write(json.dumps(payload, indent=4))    # 存整个json
        file.write('\n\n')

    response = requests.post(url, headers=headers, data=payload, timeout=60)

    ## 这里进行一系列判断，再继续下面的，避免服务器崩溃
    # 检查状态码
    if response.status_code != 200:
        print(f"API 请求失败，状态码: {response.status_code}")
        return []
    
    # 检查响应内容是否为空
    if not response.text:
        print("API 响应为空")
        return []
    
    # 检查是否为 JSON 格式
    if "application/json" not in response.headers.get("Content-Type", ""):
        print(f"非 JSON 响应: {response.text}")
        return []

    try:
        data = json.loads(response.text)
    except json.JSONDecodeError as e:
        print(f"JSON 解析错误: {e}")
        return []
      
      
    # 将数据写入文件
    with open('SD_output.txt', 'a') as file:
        file.write(json.dumps(data, indent=4))    # 存整个json
        file.write('\n\n')

    file_names = []

    # 检查并创建下载文件夹（如果不存在）
    download_folder = 'downloadImageFromSDAPI'
    if not os.path.exists(download_folder):
        os.makedirs(download_folder)
    
    print("当前状态:  ", data["status"], "    eta: ", data.get("eta"))
    flag = False
    if data.get("status") == "success":
      for attempt in range(100):
        for image_url in data["output"]:
          file_name = f'image_{current_time}_{hash(image_url)}.png'
          full_path = os.path.join(download_folder, file_name)
          success = download_image_with_retry(image_url, full_path)
          if success:
            register_image(file_name, chat_start)
            file_names.append(f'https://127.0.0.1:8080/downloads/{file_name}')
            flag = True
        if flag:
          break
    else:
      for attempt in range(100):
        await asyncio.sleep(5)  # 异步等待
        for image_url in data["future_links"]:
          file_name = f'image_{current_time}_{hash(image_url)}.png'
          full_path = os.path.join(download_folder, file_name)
          success = download_image_with_retry(image_url, full_path)
          if success:
            register_image(file_name, chat_start)
            file_names.append(f'https://127.0.0.1:8080/downloads/{file_name}')
            flag = True
        if flag:
          break

    with open('SD_output.txt', 'a') as file:
        file.write('第二次结果：\n')
        file.write(json.dumps(data, indent=4))    # 存整个json
        file.write('\n\n')
            
    print(file_names)
    return file_names
  
  except json.JSONDecodeError as e:
    print("JSON 解析错误:", e)
    return []  # 返回一个空列表以表示没有生成图片
  except Exception as e:
    print("其他错误:", e)
    return []  # 返回一个空列表以表示没有生成图片


def download_image_with_retry(image_url, file_path, retries=2, delay=5):
    for attempt in range(retries):
        try:
            # print(image_url, "    ", file_path)
            response = requests.get(image_url, timeout=10)
            # print(response)
            if response.status_code == 200:
                with open(file_path, 'wb') as file:
                    file.write(response.content)
                print(f"图片已下载：{file_path}")
                return True
            else:
                print(f"下载失败，状态码：{response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"下载图片时出错：{e}")
            if attempt < retries - 1:
                print(f"{delay} 秒后重试... ({attempt + 1}/{retries})")
                time.sleep(delay)
            else:
                print("多次尝试下载失败，放弃下载。")
                return False


# /mnt/d/project_nan/project_env/seamless/demo
style = "Realistic style, primarily in brown tones with some color, featuring detailed imagery."
text = "mdjrny-v4 style serene japanese garden, mid day, delicate white cherry blossoms covering a gracefully arching sakura tree, sunlight casting gentle shadows on a meticulously raked stone ground, tranquil ambiance, peaceful interaction between nature and carefully tended garden elements. the image should be vibrant and colorful, with high contrast and vivid colors."
# print("生成的prompt： ", ConnectOpenAI.gptGeneratePrompt(text, "", "", style))
# print(asyncio.run(connectSD(text)))