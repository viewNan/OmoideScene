from config import require_env
import os
import replicate
from datetime import datetime
import json


def process_text(filename, flag):

    require_env("REPLICATE_API_TOKEN")
    UPLOAD_FOLDER = ''

    # 检查是从哪里来的调用，决定文件夹
    if flag == 'Start':
        UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploadedImage')
    elif flag == 'Chat':
        UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'downloadImageFromSDAPI')
    
    name = os.path.join(UPLOAD_FOLDER, filename)

    with open('text_path.txt', 'a') as file:
        file.write(f'\npath:\n')
        file.write(json.dumps(name, indent=4))
        file.write('\n')
    output = replicate.run(
        "daanelson/minigpt-4:b96a2f33cc8e4b0aa23eacfce731b9c41a7d9466d9ed4e167375587b54db9423",
        input={"image": open(name, "rb"),
                "prompt":"This is a picture. Describe it.",
                "num_beams":5,
                "temperature":1.32,
                "top_p":0.9,
                "repetition_penalty":1
            }
    )

    # 储存得到的内容
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    # 将数据写入文件
    with open('texts_file.txt', 'a') as file:
        file.write(f'# Date and Time: {current_time}\n')
        file.write(json.dumps(output, indent=4))
        file.write('\n\n')


    return output





































# https://replicate.com/daanelson/minigpt-4/apihttps://replicate.com/daanelson/minigpt-4/api