import cv2
import numpy as np

def calculate_brightness(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    brightness = np.mean(hsv[:, :, 2])  # V 通道表示亮度
    return brightness

def calculate_contrast(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    contrast = np.std(gray)
    return contrast

def calculate_saturation(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    saturation = np.mean(hsv[:, :, 1])  # S 通道表示饱和度
    return saturation

def calculate_color_histogram(image):
    hist = cv2.calcHist([image], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    cv2.normalize(hist, hist)
    return hist.flatten()

# 加载源图像
# source_image_path = 'D:/project_nan/project_env/uploadedImage/RNHOK_A4V39THVQO.png'
source_image_path = 'D:/project_nan/project_env/uploadedImage/QQ20230912102734.jpg'

source_image = cv2.imread(source_image_path)

# 计算源图像的参数
source_brightness = calculate_brightness(source_image)
source_contrast = calculate_contrast(source_image)
source_saturation = calculate_saturation(source_image)
source_histogram = calculate_color_histogram(source_image)
# 提取源图像的 RGB 通道
source_b, source_g, source_r = cv2.split(source_image)


print(f"Source Brightness: {source_brightness}")
print(f"Source Contrast: {source_contrast}")
print(f"Source Saturation: {source_saturation}")
print(f"Source Color Histogram: {source_histogram}")

def adjust_brightness(image, target_brightness):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    current_brightness = np.mean(hsv[:, :, 2])
    ratio = target_brightness / current_brightness
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * ratio, 0, 255)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def adjust_contrast(image, target_contrast):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    current_contrast = np.std(gray)
    ratio = target_contrast / current_contrast
    adjusted_image = np.clip((image - 128) * ratio + 128, 0, 255)
    return adjusted_image.astype(np.uint8)

def adjust_saturation(image, target_saturation):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    current_saturation = np.mean(hsv[:, :, 1])
    ratio = target_saturation / current_saturation
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * ratio, 0, 255)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def match_histograms(source_histogram, target_image):
    target_hist = calculate_color_histogram(target_image)
    matched_image = cv2.matchTemplate(target_image, source_histogram, target_hist)
    return matched_image

def adjust_rgb_channels(target_image, source_r, source_g, source_b):
    

    # 分离目标图像的 RGB 通道
    b, g, r = cv2.split(target_image)
    print("RGB:", r,g,b)
    print("RGB2:", source_r,source_g,source_b)

    # 将目标图像的 RGB 通道调整为源图像的 RGB 通道
    r = source_r
    g = source_g
    b = source_b


    # 合并通道

    # modified_image = cv2.merge((b, g, r))   
    modified_image = cv2.merge((source_b, source_g, source_r))    
    cv2.imshow('modified Image', modified_image)

    return modified_image

# 加载目标图像
target_image_path = 'D:/project_nan/project_env/uploadedImage/f76ff68f6e3a24ca0d3031eac7c553b.png'
target_image = cv2.imread(target_image_path)

height, width = target_image.shape[:2]
new_height, new_width = height // 4, width // 4  # 将高度和宽度减半
target_image = cv2.resize(target_image, (new_width, new_height))

# cv2.imshow('Adjusted Brightness', adjust_brightness(target_image, source_brightness))
# cv2.imshow('Adjusted Saturation', adjust_saturation(target_image, source_saturation))
# cv2.imshow('Adjusted RGB Channels', adjust_rgb_channels(target_image, source_r, source_g, source_b))


# 调整目标图像的参数
# target_image = adjust_brightness(target_image, source_brightness)
# target_image = adjust_contrast(target_image, source_contrast)
# target_image = adjust_saturation(target_image, source_saturation)
target_image = adjust_rgb_channels(target_image, source_r, source_g, source_b)

# 匹配颜色直方图
# target_image = match_histograms(source_histogram, target_image)

# 显示调整后的目标图像

cv2.imshow('Adjusted Target Image', target_image)

cv2.waitKey(0)
cv2.destroyAllWindows()