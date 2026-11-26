from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from PIL import Image
from reportlab.lib.utils import ImageReader
from datetime import datetime
import os

def generate_PDF_with_image(input_file):
    file_path = os.path.join(os.path.dirname(__file__), 'ImageWithText')
    
    os.makedirs(file_path, exist_ok=True)

    # 获取当前日期时间，格式为YYYYMMDD_HHMM
    current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    # 将日期时间附加到文件名中
    output_pdf = os.path.join(file_path, f"output_postcards_{current_time}.pdf")
    
    # 创建PDF文件
    pdf_canvas = canvas.Canvas(output_pdf, pagesize=A4)
    width, height = A4  # A4纸的宽度和高度

    for img_name in input_file:
        img_path = os.path.join(file_path, img_name)

        if not os.path.exists(img_path):
            print(f"文件 {img_path} 不存在，跳过。")
            continue
            
        # 使用 ImageReader 保留图像分辨率
        img = ImageReader(img_path)
        img_width, img_height = img.getSize()

        # 按比例缩放图像以适应A4页面
        scale_factor = 0.7 * min(width / img_width, height / img_height)
        scaled_width = img_width * scale_factor
        scaled_height = img_height * scale_factor

        # 计算图像放置在页面中的位置，使其居中
        x_position = (width - scaled_width) / 2
        y_position = (height - scaled_height) / 2

        # 绘制高分辨率图像到PDF
        pdf_canvas.drawImage(img, x_position, y_position, scaled_width, scaled_height, preserveAspectRatio=True, mask='auto')

        # 添加新的一页
        pdf_canvas.showPage()

    # 保存PDF
    pdf_canvas.save()

    # 模拟URL下载路径（实际应该根据你的web服务配置）
    file_url = f"https://127.0.0.1:8080/downloadsImageWithText/output_postcards_{current_time}.pdf"
    
    return file_url

file_path = ["image_20240806_154825_-8618025534061019171_withText.png",
             "image_20240806_155012_-5266416694317645558_withText.png",
             "image_20240806_155313_6530059198701866190_withText.png",
             "image_20240806_160005_8522875409106633669_withText.png"]
# print(generate_PDF_with_image(file_path))