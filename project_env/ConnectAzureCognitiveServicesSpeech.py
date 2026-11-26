from config import require_env
import os
import azure.cognitiveservices.speech as speechsdk
from pydub import AudioSegment
import time
import ConnectOpenAI
import io
import datetime

def recognize_speech(input_filename):

    upload_folder = os.path.join(os.path.dirname(__file__), 'audio_cache')
    input_path = os.path.join(upload_folder, input_filename)
    
    # 使用该函数转换音频文件
    audio_filename = input_path[:-4]+"_01.wav"
    print("filename is ", audio_filename)
    convert_audio_for_azure(input_path, audio_filename)


    # 直接指定订阅密钥和区域
    speech_key = require_env('AZURE_SPEECH_KEY')
    speech_region = require_env('AZURE_SPEECH_REGION')
    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=speech_region)

    # speech_config = speechsdk.SpeechConfig(subscription=os.environ.get('SPEECH_KEY'), region=os.environ.get('SPEECH_REGION'))
    # speech_config.speech_recognition_language="en-US"
    speech_config.speech_recognition_language="ja-JP"   ## zh-CN

    

    audio_config = speechsdk.audio.AudioConfig(filename=audio_filename)
    speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

    all_results = []  # 用于存储所有识别到的文本

    def recognized_cb(evt):
        """Callback that processes recognized speech events."""
        if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
            print('RECOGNIZED: {}'.format(evt.result.text))
            all_results.append(evt.result.text)
        elif evt.result.reason == speechsdk.ResultReason.NoMatch:
            print("No speech could be recognized")

    done = False

    def stop_cb(evt):
        """Callback that stops continuous recognition upon receiving an event `evt`."""
        print('CLOSING on {}'.format(evt))
        nonlocal done
        done = True

    # 连接事件
    speech_recognizer.recognized.connect(recognized_cb)
    speech_recognizer.session_stopped.connect(stop_cb)                                                                                                                                                                                                                                                                                                                                                                                                                                                     
    speech_recognizer.canceled.connect(stop_cb)

    # 开始持续语音识别
    speech_recognizer.start_continuous_recognition()
    while not done:
        time.sleep(.5)

    # 停止持续语音识别
    speech_recognizer.stop_continuous_recognition()

    # 输出所有识别到的结果
    print("\nFinal Results:")
    print(" ".join(all_results))

    improveSentences = ConnectOpenAI.improveSentences("".join(all_results))

    return improveSentences

def convert_audio_for_azure(input_path, output_path):
    # 加载音频文件
    audio = AudioSegment.from_file(input_path)

    # 将音频转换为单通道（单声道），采样率为 16000 Hz
    audio = audio.set_channels(1)
    audio = audio.set_frame_rate(16000)

    # 导出音频到指定路径
    audio.export(output_path, format="wav")


# 生成语音并保存
def text_to_speech(text: str, msg_id: str, voice: str = "ja-JP-NanamiNeural") -> str:
    try:
        output_dir = os.path.join(os.getcwd(), 'audio_cache')
        os.makedirs(output_dir, exist_ok=True)

        file_path = os.path.join(output_dir, f"system_audio_{msg_id}.mp3")
        speech_key = require_env('AZURE_SPEECH_TTS_KEY')
        speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=require_env("AZURE_SPEECH_REGION"))
        speech_config.speech_synthesis_voice_name = voice
        audio_config = speechsdk.audio.AudioOutputConfig(filename=file_path)

        synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_config)
        result = synthesizer.speak_text_async(text).get()

        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            return file_path  # ✅ 返回文件路径
        else:
            cancellation_details = speechsdk.CancellationDetails(result)
            print(f"❌ 合成失败: {result.reason}")
            print(f"🧾 取消原因: {cancellation_details.reason}")
            if cancellation_details.reason == speechsdk.CancellationReason.Error:
                print(f"🧨 错误详情: {cancellation_details.error_details}")
            return None
    except Exception as e:
        print(f"❌ TTS 异常: {e}")
        return None



# print(recognize_speech(r"D:\project_nan\project_env\audio_cache\test.m4a"))

