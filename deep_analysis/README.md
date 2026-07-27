# 深度多维分析输出目录

运行 `deep_eda_analysis.py` 后自动生成，共23份CSV分析结果，分6大类。

## 1. 时间维度（3份）

- 1_time_monthly_trend.csv — 月度订单趋势
- 1_time_weekday_vs_weekend.csv — 工作日 vs 周末对比
- 1_time_hour_weekday_matrix.csv — 小时×星期订单分布矩阵

## 2. 空间维度（3份）

- 2_space_state_full_metrics.csv — 27个州全指标对比
- 2_space_top20_cities.csv — TOP20城市排名
- 2_space_region_full_comparison.csv — 五大区完整对比

## 3. 品类维度（4份）

- 3_category_full_metrics.csv — 71个品类全指标
- 3_category_top10_freight_ratio.csv — 运费占比排名
- 3_category_slowest_delivery.csv — 配送最慢品类
- 3_category_concentration.csv — 品类集中度分析

## 4. 卖家维度（3份）

- 4_seller_tier_summary.csv — 卖家四分层总结
- 4_seller_top20.csv — TOP20卖家排名
- 4_seller_concentration.csv — 卖家集中度分析

## 5. 交叉分析（5份）

- 5_cross_region_top5_category.csv — 各区域TOP5品类
- 5_cross_category_region_delivery.csv — 品类×区域时效
- 5_cross_price_region_score.csv — 价格×区域×评分
- 5_cross_month_region_trend.csv — 月度×区域趋势
- 5_cross_delivery_bad_review.csv — 配送分档×差评率

## 6. 供应链深化（4份）

- 6_sc_delivery_percentiles_detailed.csv — 配送时长详细分位数
- 6_sc_fulfillment_by_region.csv — 分区域履约三段拆解
- 6_sc_cancel_analysis.csv — 订单取消分析
- 6_sc_order_status_distribution.csv — 订单状态分布

## 汇总

- 多维分析核心指标汇总.csv — 全部核心指标一览
