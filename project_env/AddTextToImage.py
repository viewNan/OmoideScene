from PIL import Image, ImageDraw, ImageFont
import os
import textwrap

def add_text_to_image(image_path, text_lines):
    # 默认设置
    font_size = 40
    line_spacing = 10  # 段内行间距
    paragraph_spacing = 30  # 段与段之间的间距
    left_padding = 20  # 左边距和右边距一致

    # 打开原始图像
    image = Image.open(image_path)
    width, height = image.size

    # 设置字体和字体大小，使用支持日语的字体
    try:
        font = ImageFont.truetype("YuGothM.ttc", font_size)  # 使用适合显示日语的字体，如微软雅黑
    except IOError:
        font = ImageFont.load_default()

    # 计算每行的最大宽度
    max_width = width - 2 * left_padding

    # 计算文本的总高度（包括段间距）
    total_text_height = 0
    for line in text_lines:
        # 自动换行
        char_width = font.getlength("あ")
        wrapped_lines = textwrap.wrap(line, width=int(max_width // char_width))
        total_text_height += (font.getbbox("あ")[3] - font.getbbox("あ")[1]) * len(wrapped_lines) + paragraph_spacing

    # 创建一个新的图像，增加下方的白色背景区域
    new_image = Image.new('RGB', (width, height + total_text_height + 50), (255, 255, 255))
    new_image.paste(image, (0, 0))

    # 在新图像上绘制文本
    draw = ImageDraw.Draw(new_image)
    y_text = height + 35
    for line in text_lines:
        # 自动换行
        wrapped_lines = textwrap.wrap(line, width=int(max_width // char_width))
        for wrapped_line in wrapped_lines:
            draw.text((left_padding, y_text), wrapped_line, font=font, fill=(0, 0, 0))
            y_text += (font.getbbox("あ")[3] - font.getbbox("あ")[1]) + line_spacing
        y_text += paragraph_spacing - line_spacing  # 增加段间距

    # 生成新的文件名并保存
    output_path = os.path.join(os.path.dirname(__file__), 'ImageWithText')
    os.makedirs(output_path, exist_ok=True)
    base_name = os.path.basename(image_path)
    name, ext = os.path.splitext(base_name)
    new_name = f"{name}_withText{ext}"
    new_image.save(os.path.join(output_path, new_name))
    
    
    # 返回完整的 URL 路径
    # 本来是要返回图片链接直接显示到前端的，现在只需返回文件本地地址就行
    # file_url = f"https://127.0.0.1:8080/downloadsImageWithText/{new_name}"
    # return file_url
    
    return new_name

# 使用示例
# image_path = "D:\\project_nan\\project_env\\downloadImageFromSDAPI\\image_20241112_105205_1260375727560549803.png"
# text_lines = [
#     "これは最初の文です",
#     "これは二番目の文ですこれは三番目の文ですこれは三番目の文ですこれは三番目の文ですこれは三番目の文です",
#     "これは三番目の文です"
# ]

# add_text_to_image(image_path, text_lines)
