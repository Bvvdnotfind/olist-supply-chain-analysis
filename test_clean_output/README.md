# 数据清洗输出目录

运行 `data_cleaning_test.py` 后自动生成，共14个CSV文件。

## 核心文件

| 文件名 | 行数 | 说明 |
|--------|------|------|
| master_analysis.csv | 99,441 | 主分析宽表（31列），所有分析的基础 |
| order_items_detail.csv | 112,650 | 订单明细（关联品类信息） |
| category_summary.csv | 71 | 品类汇总指标 |
| seller_summary.csv | 3,095 | 卖家汇总指标 |
| geolocation_agg.csv | 19,015 | 地理坐标按邮编聚合 |

## 异常值明细

- price_outliers.csv — 价格异常（8,427条，7.48%）
- freight_outliers.csv — 运费异常（12,134条，10.77%）
- weight_outliers.csv — 重量异常（4,551条，13.81%）
- all_outliers_classified.csv — 全部异常值带分类

## 统计汇总

- missing_values_summary.csv — 原始数据缺失值统计
- cleaned_missing_summary.csv — 清洗后缺失值统计
- outliers_summary.csv — 异常值分类汇总
- data_cleaning_summary.csv — 清洗流程汇总
- 数据处理量化指标汇总.csv — 中文版完整清洗报告
