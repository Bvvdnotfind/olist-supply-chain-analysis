# 需求预测模型结果

运行 `demand_forecast_model.py` 生成的预测结果。

## 文件列表

| 文件名 | 说明 |
|--------|------|
| model_comparison.csv | ARMA vs 随机森林 双模型对比（MAE/RMSE/MAPE） |
| demand_forecast_results.csv | 总体日销量预测：实际值 vs 预测值（最后30天测试集） |
| category_forecast_results.csv | 分品类预测效果（TOP10品类） |
| region_forecast_results.csv | 分区域预测效果（巴西五大区） |

## 核心结论

- 最优模型：随机森林（Random Forest）
- 总体测试集MAPE：56.10%
- 东南部预测最准（45.89%），南部误差最大（90.58%）
- 相比ARMA基准模型，精度提升约53%
