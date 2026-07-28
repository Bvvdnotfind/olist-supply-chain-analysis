# 巴西电商Olist供应链分析项目

基于巴西Olist电商平台公开数据集的全链路供应链分析项目。

## 项目结构

```
├── README.md                              # 项目说明
├── 巴西电商供应链数据分析报告_美化版.pptx    # 最终汇报PPT（16页）
│
├── 代码/                                  # 4个核心Python脚本
│   ├── data_cleaning_test.py              # 1. 数据清洗与特征工程
│   ├── deep_eda_analysis.py               # 2. 6大类深度多维分析
│   ├── demand_forecast_model.py           # 3. 需求预测双模型
│   └── create_ppt_beautify_v2.py          # 4. 美化版PPT自动生成
│
├── raw_data/                              # 9个原始数据CSV
├── test_clean_output/                     # 清洗输出（14个CSV）
├── deep_analysis/                         # 多维分析结果（23份CSV）
├── model_results/                         # 预测模型结果（4个CSV）
├── supplementary/                         # 辅助参考文件
├── ppt_versions/                          # PPT历史版本
│
└── .gitignore
```

## 数据准备

`raw_data/` 目录已包含全部9个原始CSV，可直接使用。

如需重新获取：Kaggle搜索 Brazilian E-Commerce Public Dataset by Olist 下载，放入 raw_data/ 目录。

## 运行顺序

```
cd 代码/
python3 data_cleaning_test.py       # 第一步：生成清洗后数据
python3 deep_eda_analysis.py        # 第二步：生成多维分析
python3 demand_forecast_model.py    # 第三步：生成预测模型结果
python3 create_ppt_beautify_v2.py   # 第四步：生成最终PPT
```

## 环境依赖

- Python 3.x
- pandas、numpy
- scikit-learn（随机森林）
- statsmodels（ARMA）
- python-pptx（PPT生成）
