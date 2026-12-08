import rasterio
import numpy as np
from sklearn.decomposition import PCA

# 读取影像数据
def read_image(file_path):
    with rasterio.open(file_path) as src:
        data = src.read()  # 读取所有波段数据
        profile = src.profile  # 获取文件的元数据
    return data, profile

# 保存调整后的影像
def save_image(output_path, data, profile):
    profile.update(dtype=rasterio.float32, count=data.shape[0])
    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(data.astype(rasterio.float32))

# 执行 PCA 并调整阴影区域的主成分值
def adjust_shadow_pca(input_path, output_path, shadow_mask, adjustment_factor=1.5):
    # 读取原始影像
    data, profile = read_image(input_path)
    
    # 获取影像形状并重塑为二维数组
    original_shape = data.shape
    reshaped_data = data.reshape(data.shape[0], -1).T
    
    # 应用 PCA
    pca = PCA()
    transformed_data = pca.fit_transform(reshaped_data)

    # 调整阴影区域的主成分值
    shadow_indices = shadow_mask.flatten()  # 阴影区域的索引
    transformed_data[shadow_indices, 0] *= adjustment_factor  # 调整主成分（第一个分量）

    # 反变换回原始空间
    adjusted_data = pca.inverse_transform(transformed_data)
    adjusted_data = adjusted_data.T.reshape(original_shape)

    # 保存调整后的影像
    save_image(output_path, adjusted_data, profile)

# 示例用法
if __name__ == "__main__":
    input_tif = "test.tif"  # 输入影像路径
    output_tif = "output_adjusted.tif"  # 输出影像路径
    shadow_mask = np.load("shadow_mask.npy")  # 预定义的阴影掩膜（布尔数组）

    adjust_shadow_pca(input_tif, output_tif, shadow_mask, adjustment_factor=1.5)
