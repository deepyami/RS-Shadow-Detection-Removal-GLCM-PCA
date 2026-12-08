# Shadow detection and spectral restoration in remote sensing imagery

[English](#english) · [简体中文](#简体中文)

## English

Shadows cast by buildings and terrain can obscure land-cover boundaries. This project uses texture in the first image band to locate candidate shadows, then adjusts the original multispectral image only within the resulting mask. [Study report (Chinese)](基于空间特征和统计分析对遥感影像阴影的检测和去除.doc)

### From texture to a corrected raster

1. Divide the first band into 16 × 16 patches. The detector computes six gray-level co-occurrence matrix (GLCM) statistics for horizontal pixel pairs one pixel apart, including contrast, homogeneity and correlation.
2. Label patches with mean intensity below 100 as shadow. Standardize the features, split the patches 70/30, and train a 100-tree random forest. Its predictions form the mask below.
3. Fit principal component analysis (PCA) to all bands. Multiply the first component score by 1.5 at masked pixels and apply the inverse transform to recover the adjusted bands.

![Binary shadow mask showing the block pattern of the patch classifier](figures/shadow_mask.png)

*Each classified patch receives a single label. A shadow boundary within a patch therefore appears as a block edge.*

### Detection performance

| Reported class | Precision | Recall | F1 | Test samples |
|---|---:|---:|---:|---:|
| Shadow | 0.77 | 0.82 | 0.79 | 1,604 |
| Non-shadow | 0.60 | 0.52 | 0.55 | 816 |
| Weighted average | 0.71 | 0.72 | 0.71 | 2,420 |

Overall accuracy was 0.72. The detector recovered 82% of shadow samples, while nearly half the non-shadow samples were also marked for correction. The supplied script generates its reference labels from brightness, so these scores measure agreement with that rule. The restoration comparison is visual.

![PCA-adjusted scene on the left and original scene on the right](figures/restoration_compare.png)

*Left, PCA-adjusted image. Right, original image. Compare the shaded areas around buildings and roads.*

### Run the example

From the project directory, supply your own multispectral `test.tif` with an 8-bit first band. The detector writes `shadow_mask.npy`. The second script reads that mask and the same raster to write `output_adjusted.tif`.

```bash
python -m pip install -r requirements.txt
python src/shadow_detection.py
python src/shadow_removal.py
```

## 简体中文

建筑和地形投下的阴影会遮蔽地物边界。本项目先用影像第一波段的纹理定位疑似阴影，再用生成的掩膜限定多光谱影像的调整范围。[研究报告原文](基于空间特征和统计分析对遥感影像阴影的检测和去除.doc)

### 从纹理特征到校正影像

1. 将第一波段划分为 16 × 16 像素的图块。检测脚本统计水平方向上相距一个像素的灰度组合，提取对比度、同质性、相关性等六项灰度共生矩阵（GLCM）特征。
2. 将平均灰度低于 100 的图块标为阴影。标准化特征后，按 70/30 划分训练集和测试集，用 100 棵树的随机森林预测每个图块的类别，拼成下图的掩膜。
3. 对全部波段进行主成分分析（PCA），将掩膜内像素的第一主成分得分乘以 1.5，再逆变换回各波段。

![图块分类得到的二值阴影掩膜](figures/shadow_mask.png)

*每个图块只有一个类别，因此穿过图块内部的阴影边界在掩膜中呈块状。*

### 检测效果

| 报告类别 | 精确率 | 召回率 | F1 分数 | 测试样本数 |
|---|---:|---:|---:|---:|
| 阴影 | 0.77 | 0.82 | 0.79 | 1,604 |
| 非阴影 | 0.60 | 0.52 | 0.55 | 816 |
| 加权平均 | 0.71 | 0.72 | 0.71 | 2,420 |

总体准确率为 0.72。模型识别出了 82% 的阴影样本，同时也将近半数非阴影样本纳入了校正范围。仓库脚本用亮度阈值生成参考标签，因此这些指标衡量的是模型与该规则的一致程度。复原效果可通过下图作目视比较。

![左侧为 PCA 调整后的影像，右侧为原图](figures/restoration_compare.png)

*左图为调整结果，右图为原图，可对照建筑物与道路周围的暗部。*

### 运行示例

在项目目录中放入自备的多光谱影像 `test.tif`，第一波段使用 8 位灰度。检测脚本生成 `shadow_mask.npy`，校正脚本读取该掩膜和同一幅影像，输出 `output_adjusted.tif`。

```bash
python -m pip install -r requirements.txt
python src/shadow_detection.py
python src/shadow_removal.py
```
