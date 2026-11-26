from openai import OpenAI
import json
from datetime import datetime
import atexit
import os
from config import require_env



chat_history_system = []
chat_history_user = []
image_chat_index = []   ## In sentence i, a new image is generated
image_prompt_history = []
background_keywords = ""
check_relevance = []


        # "こんにちは。",
        # "はい、思い出した。",
        # "大きい町の景色です。",
        # "そこには、私の記憶の中で一番美しい景色が広がっていました。至る所に人々があふれ、街中を行きかっていました。"
        # "たくさん高い建物がありました。",
        # "綺麗なカフェがありました。",
        # "卓球をやりました。"


# 加载 .env 文件中的环境变量


api_key = require_env("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

def runGPT(prompt):
    messages = [{"role": "user", "content": prompt}]

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
    )
    
    # print('response_message:\n', response["choices"][0]["message"])
    return response

## 每个函数的运行结果存储
def writeIntoFile(prompt, response, function_name):
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    # 新版 SDK：是 pydantic 对象（有 model_dump）
    if hasattr(response, "model_dump"):
        response_dict = response.model_dump()
    # 如果已经是 dict，直接用
    elif isinstance(response, dict):
        response_dict = response
    # 如果是字符串等其他类型，封装一下
    else:
        response_dict = {"response": response}
        
        
    log_data = {
        "timestamp": current_time,
        "prompt": prompt,
        "response": response_dict
    }
    with open(f"text_OpenAIFunctionResults.txt", 'w', encoding='utf-8') as file:
        json.dump(log_data, file, indent=4, ensure_ascii=False)
        
    print("***执行操作: ", function_name)
    return

## 获取对话的历史
def getChatHistory():
    text = ""
    max_length = max(len(chat_history_system), len(chat_history_user))
    
    for i in range(max_length):
        if i < len(chat_history_user):
            text += "User: " + chat_history_user[i] + "\n"        
        if i < len(chat_history_system) - 1:   ## 最后一条问题是新的，不算进去
            text += "System: " + chat_history_system[i] + "\n"
    return text

def gptGeneratePrompt(text, style):
    # 提高对场景细节的关注，避免简单的关键词匹配
    sentences = """
                Let's refine the story into a vivid image prompt for AI, considering the background keywords that provide additional context. 
                Focus on capturing unique environmental details, specific emotions, and key actions that set this scene apart from others. 
                Here's the process:
                1. Start by clearly defining the unique environment, atmosphere, and primary emotions.
                2. Highlight distinctive elements like specific objects, characters, and interactions that are central to the scene.
                3. Craft the description in a way that emphasizes these differences and avoids generic descriptions.
                
                Important: Please focus on the "Present text" as it is likely a new topic. Prioritize generating the image prompt based on the "Present text" while considering any background context if necessary.
                
                Example of an improved prompt format: serene forest clearing, early morning, soft sunlight filtering through dense green leaves, a lone deer quietly grazing, peaceful, tranquil atmosphere, nature in harmony.
                
                Only return the prompt, succinctly and richly described.
                """

    full_prompt = f"{sentences}\nBackground keywords: [{background_keywords}]\nPrevious content: [{getChatHistory()}]\nPresent text: [{text}]"
   
    # 生成图像描述
    response = runGPT(full_prompt)

    # 获取生成的图像 prompt
    generated_prompt = response.choices[0].message.content

    # 根据不同的风格限制颜色
    if "black and white" in style.lower():
        color_limitation = "The image should be strictly black and white, with no colors or color-related details."
    elif "brown tones" in style.lower():
        color_limitation = "The image should primarily use brown tones, with minimal other colors."
    elif "colorful" in style.lower():
        color_limitation = "The image should be vibrant and colorful, with high contrast and vivid colors."
    else:
        color_limitation = "Ensure the image aligns with the specified style, avoiding any conflicting color schemes."
    
    # 最终生成带风格限制的 prompt
    final_prompt = f"{generated_prompt}. {color_limitation}"
    writeIntoFile(full_prompt, final_prompt, "GeneratePrompt")

    
    # 存储生成的 prompt
    image_prompt_history.append(final_prompt)
    # print("final_prompt: ",final_prompt)

    return final_prompt


def extractBackgroundKeywords(content):
    global background_keywords 
    
    sentences = """
                Extract keywords from the context below.
                """
    
    sentences = """
                I will give you a description about a person's background.
                You need to extract the background keywords in this description including time, place, person, gender, date and so on.
                
                I will give you an example.
                Example: 
                This is a photo of me when I was a child. 
                I was only 10 years old at the time and was in the fourth grade of elementary school. 
                This photo was taken when my mother took me to the zoo.
                
                You need to extract keywords.The key words in the above description are 10 years old, fourth grade, mother, zoo.

                Now I will give you a paragraph, and extract keywords. Just reply keywords, no extra return. 
                Please note that each keyword should be displayed in a new line in the reply. There is no need to add dots.
                """
    
    full_prompt = sentences + "\n" + content
    response = runGPT(full_prompt)
    writeIntoFile(full_prompt, response, "extractBackgroundKeywords")
    
    background_keywords = response.choices[0].message.content ## 关键词存储到本地
    # print("Extract background keywords sucuessfully! background_keywords: " + background_keywords)
    return "Extract background keywords sucuessfully! "


def askQuestions(text):
    # 得到用户回复的消息，持续地问问题

    sentences = """
                You are a conversation partner for an elderly person with dementia, focusing on reminiscence therapy.
                Depending on the user's response, either ask a new relevant question in Japanese or continue the conversation naturally.
                If the user provides a brief or unclear response, ask them for more details to encourage deeper reflection.
                If the user’s response doesn’t warrant a new question, simply acknowledge or respond to what they’ve said, following the flow of conversation.
                Make sure to adapt to any topic changes initiated by the user.
                Ensure the response is concise, without greetings or unrelated commentary.
                Avoid repeating similar questions or statements, and keep the conversation engaging and fresh.
               """

    full_prompt = (f"{sentences}\n"
                f"Background keywords: [{background_keywords}]\n"
                f"Previous content: [{getChatHistory()}]\n"
                f"Present text: [{text}]")
    
    response = runGPT(full_prompt)
    writeIntoFile(full_prompt, response, "askQuestions")
    
    ## 存一下系统的问题
    new_question = response.choices[0].message.content
    chat_history_system.append(new_question)
    
    ## 检查信息储存情况
    print("chat_history_user: ",chat_history_user)
    return new_question


def checkRelevance(text):
    # 检查用户是否更换了一个新的话题

    sentences = """
            Now I will give you two texts, put them in two pairs of [].
            The first one is the previous chat history, and the second one is the present text.
            Please rate how related these two texts are on a 0 to 100 scale, with 0 being completely unrelated and 100 being the same.
            Focus on identifying significant shifts in key themes, environments, or actions.
            Avoid being too strict if the theme remains consistent but details change.
            Return only one number.
            """
    full_prompt = (f"{sentences}\n"
                f"Previous content: [{getChatHistory()}]\n"
                f"Present text: [{text}]")

    response = runGPT(full_prompt)
    writeIntoFile(full_prompt, response, "checkRelevance")
    
    relevance_score = response.choices[0].message.content
    check_relevance.append(relevance_score)
    # 判断大小，返回是否需要更新图片
    flag = ""
    print("相关程度：", relevance_score)
    try:
        if float(relevance_score) <= 70: 
            flag = "Image update needed."
            image_chat_index.append(len(chat_history_user))  ## 把用户对话条数做标记
        else:
            flag = "Image update not need."
    except ValueError:
        print("无法转换：", flag)
    print("是否需要更新图片：",flag)
    
    return flag


def improveSentences(sentences):
    content = """
            Now I will give you one or some sentences. You need to improve their formality.
            For example:  [その時間に私は。 奈良に旅行していました。]
            You need to revise the sentence according to the correct punctuation rules, delete unnecessary symbols, and add correct punctuations.
            So you output その時間に、私は奈良に旅行していました。 without brackets.
            Note that there is no need to change the vocabulary, just delete the extra symbols.
            And just output the improved sentences. No extra output.
            """
    full_prompt =  content + "\n[" + sentences + "]"
    response = runGPT(full_prompt)
    writeIntoFile(full_prompt, response, "improveSentences")
    
    
    ## 存用户的回答
    new_content = response.choices[0].message.content
    chat_history_user.append(new_content)
    
    return new_content


def divideSentencesWithTopic():
    
    return 

# 测试用
def run_conversation1(prompt):
    content = """
        This photograph was taken in the spring of 2023 while I was walking along the banks of the Kamo River. The cherry blossoms were in full bloom, an enchanting sight indeed. Many people had come to view the sakura, drawn by the splendor of the soft pink and white flowers set against the clear blue sky. In the tranquil atmosphere, the river flowed gently, mirroring the delicate blossoms that occasionally drifted onto its surface. The tree, with its white blossoms, stood out vividly, solitary yet majestic in the foreground of the scene, with the serene blue sky as the perfect backdrop. There was a peacefulness in the air, punctuated by the quiet conversations of the visitors and the occasional flutter of petals in the breeze. Such beauty was a testament to the season, a symbol of rebirth and fleeting moments captured in this single frame.
            """
    prompt = """
            Key words/phrases for prompt generation:
        - Spring walk
        - Kamo River, 2023
        - Sakura in full bloom
        - White flowers against blue sky
        - Crowded river banks
        - Scene pulsing with life yet peaceful
        - Old, solitary tree
        - Branches with heavy clusters of petals
        - Simplicity of the moment
        - Tree, river flow, sky above
            """
    return content, prompt





# print(run_conversation("A little girl"))
# print(askQuestions("这张照片是在京都公益纤维大学的校园里面拍摄的。那天的蓝天和白云非常漂亮。","","京都 | 公益 | 纤维 | 大学 | 校园 | 蓝天 | 白云 | 漂亮"))