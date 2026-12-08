import cv2
import numpy as np
from skimage.feature import graycomatrix, graycoprops
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from osgeo import gdal

# 读取影像
def read_image(file_path):
    dataset = gdal.Open(file_path)
    band = dataset.GetRasterBand(1)  # 读取第一个波段
    image = band.ReadAsArray()
    return image

# 灰度共生矩阵特征提取
def extract_glcm_features(image, distances=[1], angles=[0]):
    features = []
    glcm = graycomatrix(image, distances=distances, angles=angles, levels=256, symmetric=True, normed=True)
    features.append(graycoprops(glcm, 'contrast')[0, 0])
    features.append(graycoprops(glcm, 'dissimilarity')[0, 0])
    features.append(graycoprops(glcm, 'homogeneity')[0, 0])
    features.append(graycoprops(glcm, 'ASM')[0, 0])
    features.append(graycoprops(glcm, 'energy')[0, 0])
    features.append(graycoprops(glcm, 'correlation')[0, 0])
    return np.array(features)

# 数据预处理
def preprocess(image, patch_size=16):
    h, w = image.shape
    features = []
    positions = []  # 保存每个块的位置
    for i in range(0, h - patch_size, patch_size):
        for j in range(0, w - patch_size, patch_size):
            patch = image[i:i + patch_size, j:j + patch_size]
            features.append(extract_glcm_features(patch))
            positions.append((i, j))  # 记录块的起始位置
    return np.array(features), positions

# 标签生成规则（需要根据任务自行定义）
def determine_label(patch):
    mean_intensity = patch.mean()
    return 1 if mean_intensity < 100 else 0  # 阴影为1，非阴影为0

# 生成阴影掩膜
def generate_shadow_mask(image, classifier, patch_size=16):
    h, w = image.shape
    mask = np.zeros((h, w), dtype=bool)  # 初始化掩膜

    features, positions = preprocess(image, patch_size=patch_size)
    features = scaler.transform(features)  # 标准化
    predictions = classifier.predict(features)  # 分类预测

    for (i, j), pred in zip(positions, predictions):
        if pred == 1:  # 如果分类为阴影
            mask[i:i + patch_size, j:j + patch_size] = True

    return mask

# 主程序
if __name__ == "__main__":
    image_path = "test.tif"
    image = read_image(image_path)

    # 特征提取和标签准备（仅用于训练）
    features, positions = preprocess(image)
    labels = np.array([determine_label(image[i:i + 16, j:j + 16]) for i, j in positions])

    # 数据标准化
    scaler = StandardScaler()
    features = scaler.fit_transform(features)

    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(features, labels, test_size=0.3, random_state=42)

    # 训练分类器
    classifier = RandomForestClassifier(n_estimators=100, random_state=42)
    classifier.fit(X_train, y_train)

    # 测试分类器
    y_pred = classifier.predict(X_test)
    print(classification_report(y_test, y_pred))

    # 生成阴影掩膜
    shadow_mask = generate_shadow_mask(image, classifier, patch_size=16)

    # 保存阴影掩膜为布尔数组并导出为 .npy 文件
    np.save("shadow_mask.npy", shadow_mask)
    print("阴影掩膜已保存为 shadow_mask.npy 文件")