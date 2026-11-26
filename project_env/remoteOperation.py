from config import require_env
import uuid
import paramiko
import os
import requests

def read_remote_file(host, port, username, private_key_path, remote_file_path):
    # 创建SSH客户端
    client = paramiko.SSHClient()
    client.load_system_host_keys()
    client.set_missing_host_key_policy(paramiko.RejectPolicy())

    # 连接到远程服务器
    client.connect(hostname=host, port=port, username=username, key_filename=private_key_path)

    # 使用SSH客户端读取文件
    sftp_client = client.open_sftp()
    with sftp_client.file(remote_file_path, 'rb') as remote_file:
        content = remote_file.read()
        
    # 确保downloadImage目录存在
    if not os.path.exists("downloadImage"):
        os.makedirs("downloadImage")

    # 定义要保存的本地路径
    local_file_path = os.path.join("downloadImage", os.path.basename(remote_file_path))

    # 将内容写入本地文件
    with open(local_file_path, 'wb') as local_file:
        local_file.write(content)

    # 关闭连接
    client.close()
    return content

# 变量（请按实际情况填写）
HOST = require_env('SSH_HOST')
PORT = int(os.getenv("SSH_PORT", "22"))
USERNAME = require_env('SSH_USERNAME')
PRIVATE_KEY_PATH = os.path.expanduser(require_env("SSH_PRIVATE_KEY_PATH"))




##### 读取文件
# file_content = read_remote_file(HOST, PORT, USERNAME, PRIVATE_KEY_PATH, REMOTE_FILE_PATH)
# print(file_content)


##### 调用云端API
# 服务器地址，根据实际情况修改
HTTP_PORT = int(os.getenv("REMOTE_HTTP_PORT", "6006"))
SERVER_URL = f"http://localhost:{HTTP_PORT}"   # 因为连接了ssh，所以这里就用localhost就可以，不用服务器网址

# 准备你的prompt数据
data_to_send = {
    "client_id": str(uuid.uuid4()),
    "prompt":{
       "3":{
          "inputs":{
             "seed":896515193498037,
             "steps":20,
             "cfg":8,
             "sampler_name":"euler",
             "scheduler":"normal",
             "denoise":1,
             "model":[
                "4",
                0
             ],
             "positive":[
                "6",
                0
             ],
             "negative":[
                "7",
                0
             ],
             "latent_image":[
                "5",
                0
             ]
          },
          "class_type":"KSampler"
        },
        "4":{
            "inputs":{
                "ckpt_name":"sd_xl_refiner_1.0.safetensors"
            },
            "class_type":"CheckpointLoaderSimple"
        },
        "5":{
            "inputs":{
                "width":512,
                "height":512,
                "batch_size":1
            },
            "class_type":"EmptyLatentImage"
        },
        "6":{
            "inputs":{
                "text":"masterpiece best quality girl",
                "clip":[
                    "4",
                    1
                ]
            },
            "class_type":"CLIPTextEncode"
        },
        "7":{
            "inputs":{
                "text":"bad hands",
                "clip":[
                    "4",
                    1
                ]
            },
            "class_type":"CLIPTextEncode"
        },
        "8":{
            "inputs":{
                "samples":[
                    "3",
                    0
                ],
                "vae":[
                    "4",
                    2
                ]
            },
            "class_type":"VAEDecode"
        },
        "9":{
            "inputs":{
                "filename_prefix":"ComfyUI",
                "images":[
                    "8",
                    0
                ]
            },
            "class_type":"SaveImage"
        }
         # ...其他节点
    },
    "extra_data": {
        # ...根据需要填写
    }
}

response = requests.post(f"{SERVER_URL}/prompt", json=data_to_send)
data = response.json()
print(data)
