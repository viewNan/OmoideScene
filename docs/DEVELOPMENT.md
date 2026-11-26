# Development guide / 開発ガイド

This guide covers local setup for the OmoideScene prototype. For the project story and a visual walkthrough, see the [project overview](../README.md).

## 私密配置

后端统一从 `project_env/.env` 读取配置，与启动时所在目录无关。真实 `.env`、证书、日志、上传照片、录音和生成结果都只保存在本地；公开仓库仅包含 `.env.example`。

```sh
cp project_env/.env.example project_env/.env
python3 -c 'import secrets; print(secrets.token_urlsafe(48))'
```

把生成的随机字符串填入 `FLASK_SECRET_KEY`，再填写所用服务的密钥和地址。`OPENAI_API_KEY` 为主流程必需；其余配置按使用的功能填写。`AZURE_SPEECH_TTS_KEY` 用于语音合成，`AZURE_SPEECH_KEY` 用于语音识别。SSH 配置仅供 `remoteOperation.py` 使用，该脚本要求远程主机已加入本机 `known_hosts`。

不要把密钥写到 Vue 前端或 `VUE_APP_*` 变量中：前端环境变量会被打包并发送到浏览器。

## 本地运行

这是原型代码的公开清理版。后端原有依赖尚无完整锁定文件，需要在独立 Python 虚拟环境中准备 Flask、Flask-CORS、Flask-SocketIO、OpenAI、python-dotenv、Azure SDK、Replicate、Gradio Client、Celery、gevent、requests、Pillow、reportlab、pydub 等对应依赖；部分实验脚本还依赖 OpenCV、TensorFlow 或 Paramiko。音频处理需要 FFmpeg，异步任务需要 Redis。

主流程默认使用本地 HTTPS，后端证书路径为 `project_env/ssl/server.crt` 和 `project_env/ssl/server.key`，仅使用本地生成、受信任的开发证书，私钥不要提交。前端运行端口需要与后端区分：

```sh
cd project_env
python app.py
```

另开终端，在仓库根目录先安装共用依赖：

```sh
npm ci
cd my_vue_app
npm ci
npm run serve -- --port 8081
```

前端当前通过 `https://127.0.0.1:8080` 调用后端。此版本面向本地实验；尚未完成面向公网运行所需的认证、用户数据隔离与生产部署加固。

## 公开前检查

```sh
python3 scripts/check_public.py
python3 -m unittest discover -s tests -v
```

检查 Git 暂存区（没有暂存改动时检查当前索引）中的敏感文件和常见密钥格式。该检查不能代替服务后台撤销旧密钥，也不能保证识别所有形式的隐私信息。

公开版本使用全新的提交历史，不包含原项目的旧提交与标签。原项目为私有仓库；凭据曾被提交不等于已经公开泄露。请根据原仓库的访问权限、共享范围和服务使用记录判断是否需要轮换密钥。新公开仓库不包含真实凭据或旧提交历史。
