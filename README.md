# 巴西电商Olist供应链分析项目

基于巴西Olist电商平台公开数据集的全链路供应链分析项目。

## 项目结构

```
├── data_cleaning_test.py                 # 脚本1：数据清洗与特征工程
├── deep_eda_analysis.py                  # 脚本2：6大类深度多维分析
├── demand_forecast_model.py              # 脚本3：ARMA+随机森林双模型需求预测
├── create_ppt_beautify_v2.py             # 脚本4：美化版PPT自动生成
├── 巴西电商供应链数据分析报告_美化版.pptx   # 最终汇报PPT（16页）
├── test_clean_output/                    # 清洗输出汇总（运行脚本1生成）
├── deep_analysis/                        # 多维分析结果（运行脚本2生成）
├── model_results/                        # 需求预测模型结果（运行脚本3生成）
├── supplementary/                        # 辅助参考文件（数据来源标注、文件清单等）
└── .gitignore
```

## 数据准备

运行脚本前需要将以下9个原始CSV放在项目根目录：

| 文件名 | 记录数 | 说明 |
|--------|--------|------|
| customers_dataset.csv | 99,441 | 客户信息 |
| geolocation_dataset.csv | 1,000,163 | 地理坐标 |
| order_payments_dataset.csv | 103,886 | 支付明细 |
| order_items_dataset.csv | 112,650 | 订单商品明细 |
| order_reviews_dataset.csv | 99,224 | 用户评价 |
| orders_dataset.csv | 99,441 | 订单主表 |
| product_category_name_translation.csv | 71 | 品类葡英翻译 |
| products_dataset.csv | 32,951 | 产品信息 |
| sellers_dataset.csv | 3,095 | 卖家信息 |

数据来源：Kaggle - Brazilian E-Commerce Public Dataset by Olist

## 运行顺序

```
python3 data_cleaning_test.py       # 第一步：生成清洗后数据（test_clean_output/）
python3 deep_eda_analysis.py        # 第二步：生成多维分析（deep_analysis/）
python3 demand_forecast_model.py    # 第三步：生成预测模型结果
python3 create_ppt_beautify_v2.py   # 第四步：生成最终PPT
```

## 环境依赖

- Python 3.x
- pandas、numpy
- scikit-learn（随机森林）
- statsmodels（ARMA）
- python-pptx（PPT生成）
