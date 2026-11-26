import cv2
import numpy as np

def adjust_contrast_brightness(image, contrast=1.0, brightness=0):
    """
    调整图像的对比度和亮度
    :param image: 输入图像
    :param contrast: 对比度，默认值为1.0
    :param brightness: 亮度，默认值为0
    :return: 处理后的图像
    """
    new_image = np.clip(contrast * image + brightness, 0, 255).astype(np.uint8)
    return new_image

def adjust_saturation(image, saturation_scale=1.0):
    """
    调整图像的饱和度
    :param image: 输入图像
    :param saturation_scale: 饱和度比例，默认值为1.0
    :return: 处理后的图像
    """
    hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hsv_image[:, :, 1] = np.clip(hsv_image[:, :, 1] * saturation_scale, 0, 255)
    return cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR)

def adjust_sharpness(image, sharpness_factor=1.0):
    """
    调整图像的锐度
    :param image: 输入图像
    :param sharpness_factor: 锐度因子，默认值为1.0
    :return: 处理后的图像
    """
    kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
    if sharpness_factor != 1.0:
        kernel = kernel * sharpness_factor
    new_image = cv2.filter2D(image, -1, kernel)
    return new_image

def process_image_parameters(src_image_path, dest_image_path):
    """
    从源图像提取参数并应用到目标图像
    :param src_image_path: 源图像路径
    :param dest_image_path: 目标图像路径
    :return: 处理后的目标图像
    """
    src_image = cv2.imread(src_image_path)
    dest_image = cv2.imread(dest_image_path)

    if src_image is None or dest_image is None:
        print("Error: Could not open or find the images.")
        return None

    # 示例参数
    contrast = 1.2
    brightness = 50
    saturation_scale = 1.5
    sharpness_factor = 1.2

    # 调整目标图像的参数
    dest_image = adjust_contrast_brightness(dest_image, contrast, brightness)
    dest_image = adjust_saturation(dest_image, saturation_scale)
    dest_image = adjust_sharpness(dest_image, sharpness_factor)

    new_size = (int(dest_image.shape[1] * 0.4), int(dest_image.shape[0] * 0.4))
    dest_image = cv2.resize(dest_image, new_size, interpolation=cv2.INTER_AREA)


    # 保存处理后的目标图像
    cv2.imwrite('processed_' + dest_image_path, dest_image)

    return dest_image

# 示例使用
src_image_path = 'D:/project_nan/project_env/uploadedImage/f76ff68f6e3a24ca0d3031eac7c553b.png'
dest_image_path = 'D:/project_nan/project_env/uploadedImage/RNHOK_A4V39THVQO.png'
processed_image = process_image_parameters(src_image_path, dest_image_path)

if processed_image is not None:
    cv2.imshow('Processed Image', processed_image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
