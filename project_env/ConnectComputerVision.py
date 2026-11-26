from config import require_env
from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from azure.cognitiveservices.vision.computervision.models import VisualFeatureTypes
from msrest.authentication import CognitiveServicesCredentials

import os
import json
from datetime import datetime

def connectImageDescribe(filename, flag):

    # region = os.environ['ACCOUNT_REGION']
    # key = os.environ['ACCOUNT_KEY']

    region = require_env('AZURE_VISION_REGION')
    key = require_env('AZURE_VISION_KEY')
    credentials = CognitiveServicesCredentials(key)
    client = ComputerVisionClient(
        endpoint="https://" + region + ".api.cognitive.microsoft.com/",
        credentials=credentials
    )

    domain = "landmarks"

    # 检查是从哪里来的调用，决定文件夹
    if flag == 'Start':
        UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploadedImage')
    elif flag == 'Chat':
        UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'downloadImageFromSDAPI')
    
    image_path = os.path.join(UPLOAD_FOLDER, filename)

    # url = "https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/Broadway_and_Times_Square_by_night.jpg/450px-Broadway_and_Times_Square_by_night.jpg"
    
    language = "en"
    max_descriptions = 3

    with open(image_path, "rb") as image_stream:
        analysis = client.describe_image_in_stream(image_stream, max_descriptions, language)


    # for caption in analysis.captions:
    #     print(caption.text)
    #     print(caption.confidence)


    # 手动提取 ImageDescription 对象中的数据
    analysis_data = {
        "captions": [{"text": caption.text, "confidence": caption.confidence} for caption in analysis.captions],
        "tags": analysis.tags,
        "request_id": analysis.request_id,
        "metadata": {
            "height": analysis.metadata.height,
            "width": analysis.metadata.width,
            "format": analysis.metadata.format
        }
    }

    response = "Description: " + analysis_data["captions"][0]["text"] + "\nTags: "
    for tag in analysis_data["tags"]:
        response = response + tag + " "
    print("Result From Azure Computer Vision: ", response)

    # 将数据写入文件
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')    
    with open('text_azureComputerVision.txt', 'a') as file:
        file.write(f'# Date and Time: {current_time}\n')
        file.write(f'\nResult from Azure Computer Vision:\n')
        file.write(json.dumps(analysis_data, indent=4))
        file.write('\n')
        
    return(response)

# print(connectImageDescribe("sakura tree.jpg", "Start"))