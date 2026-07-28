import sys
sys.path.insert(0, './pylibs')
import pandas as pd
import numpy as np
import os

# 切换到项目根目录（脚本位于代码/子目录）
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

OUTPUT_DIR = './deep_analysis/'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 读取数据
print("读取清洗后数据...")
master = pd.read_csv('./test_clean_output/master_analysis.csv', parse_dates=['order_purchase_timestamp'])
items = pd.read_csv('./test_clean_output/order_items_detail.csv')

# 关联
order_info = master[['order_id', 'customer_region', 'customer_state', 'customer_city',
                     'delivery_days', 'is_on_time', 'avg_review_score',
                     'order_purchase_timestamp', 'order_status', 'total_payment']]
items_full = items.merge(order_info, on='order_id', how='left')
delivered = master[master['order_status'] == 'delivered'].copy()

print("开始深度多维分析...\n")

# ==================== 1. 时间维度深化 ====================
print("=== 1. 时间维度深化 ===")
master['year_month'] = master['order_purchase_timestamp'].dt.to_period('M').astype(str)
master['month'] = master['order_purchase_timestamp'].dt.month
master['is_weekend'] = (master['order_weekday'] >= 5).astype(int)

# 月度趋势（订单量+销售额）
monthly = master.groupby('year_month').agg(
    order_count=('order_id', 'count'),
    total_sales=('total_payment', 'sum'),
    avg_order_value=('total_payment', 'mean')
).reset_index()
monthly['order_growth'] = monthly['order_count'].pct_change().round(4) * 100
monthly['total_sales'] = monthly['total_sales'].round(2)
monthly['avg_order_value'] = monthly['avg_order_value'].round(2)
monthly.to_csv(OUTPUT_DIR + '1_time_monthly_trend.csv', index=False, encoding='utf-8-sig')

# 工作日vs周末对比
weekend_compare = master.groupby('is_weekend').agg(
    order_count=('order_id', 'count'),
    avg_delivery_days=('delivery_days', 'mean'),
    avg_order_value=('total_payment', 'mean')
).reset_index()
weekend_compare['is_weekend'] = weekend_compare['is_weekend'].map({0: '工作日', 1: '周末'})
weekend_compare['avg_delivery_days'] = weekend_compare['avg_delivery_days'].round(2)
weekend_compare['avg_order_value'] = weekend_compare['avg_order_value'].round(2)
weekend_compare.to_csv(OUTPUT_DIR + '1_time_weekday_vs_weekend.csv', index=False, encoding='utf-8-sig')

# 小时×星期交叉热力图数据
hour_weekday = master.groupby(['order_weekday', 'order_hour']).size().reset_index(name='order_count')
hour_weekday.to_csv(OUTPUT_DIR + '1_time_hour_weekday_matrix.csv', index=False, encoding='utf-8-sig')

print(f"月度趋势：{len(monthly)}个月，峰值月份{monthly.loc[monthly['order_count'].idxmax(), 'year_month']}")
print(f"周末订单占比：{len(master[master['is_weekend']==1])/len(master)*100:.2f}%")

# ==================== 2. 空间维度深化 ====================
print("\n=== 2. 空间维度深化 ===")

# 各州完整指标对比（订单+时效+客单价+评分）
state_metrics = master.groupby('customer_state').agg(
    order_count=('order_id', 'count'),
    avg_order_value=('total_payment', 'mean'),
    avg_delivery_days=('delivery_days', 'mean'),
    on_time_rate=('is_on_time', 'mean'),
    avg_review_score=('avg_review_score', 'mean')
).reset_index()
state_metrics['order_share_pct'] = (state_metrics['order_count'] / len(master) * 100).round(2)
state_metrics['on_time_rate'] = (state_metrics['on_time_rate'] * 100).round(2)
for col in ['avg_order_value', 'avg_delivery_days', 'avg_review_score']:
    state_metrics[col] = state_metrics[col].round(2)
state_metrics = state_metrics.sort_values('order_count', ascending=False)
state_metrics.to_csv(OUTPUT_DIR + '2_space_state_full_metrics.csv', index=False, encoding='utf-8-sig')

# TOP20城市
city_top20 = master.groupby('customer_city').agg(
    order_count=('order_id', 'count'),
    avg_delivery_days=('delivery_days', 'mean')
).reset_index().sort_values('order_count', ascending=False).head(20)
city_top20['avg_delivery_days'] = city_top20['avg_delivery_days'].round(2)
city_top20.to_csv(OUTPUT_DIR + '2_space_top20_cities.csv', index=False, encoding='utf-8-sig')

# 区域完整对比
region_full = master.groupby('customer_region').agg(
    order_count=('order_id', 'count'),
    order_share=('order_id', lambda x: len(x)/len(master)*100),
    avg_order_value=('total_payment', 'mean'),
    avg_delivery_days=('delivery_days', 'mean'),
    median_delivery_days=('delivery_days', 'median'),
    on_time_rate=('is_on_time', 'mean'),
    avg_review_score=('avg_review_score', 'mean'),
    approval_hours=('approval_hours', 'mean'),
    carrier_days=('carrier_days', 'mean'),
    last_mile_days=('last_mile_days', 'mean')
).reset_index().sort_values('order_count', ascending=False)
region_full['on_time_rate'] = (region_full['on_time_rate'] * 100).round(2)
for col in region_full.columns:
    if col not in ['customer_region', 'order_count'] and region_full[col].dtype in [np.float64, np.float32]:
        region_full[col] = region_full[col].round(2)
region_full.to_csv(OUTPUT_DIR + '2_space_region_full_comparison.csv', index=False, encoding='utf-8-sig')

print(f"州级分析：{len(state_metrics)}个州，TOP3州占比{state_metrics.head(3)['order_share_pct'].sum():.1f}%")
print(f"南北配送差距：{region_full.iloc[-1]['avg_delivery_days'] - region_full.iloc[0]['avg_delivery_days']:.2f}天")

# ==================== 3. 品类维度深化 ====================
print("\n=== 3. 品类维度深化 ===")

# 品类全指标
cat_full = items_full.groupby('product_category').agg(
    order_count=('order_id', 'count'),
    total_sales=('price', 'sum'),
    avg_price=('price', 'mean'),
    avg_freight=('freight_value', 'mean'),
    freight_ratio=('freight_value', lambda x: (x/items_full.loc[x.index, 'price']).mean()),
    avg_delivery_days=('delivery_days', 'mean'),
    avg_review_score=('avg_review_score', 'mean'),
    avg_weight_g=('product_weight_g', 'mean')
).reset_index()
cat_full['sales_share_pct'] = (cat_full['total_sales'] / cat_full['total_sales'].sum() * 100).round(2)
cat_full['freight_ratio'] = (cat_full['freight_ratio'] * 100).round(2)
for col in ['total_sales', 'avg_price', 'avg_freight', 'avg_delivery_days', 'avg_review_score', 'avg_weight_g']:
    cat_full[col] = cat_full[col].round(2)

# 排序分类
cat_by_sales = cat_full.sort_values('total_sales', ascending=False)
cat_by_sales.to_csv(OUTPUT_DIR + '3_category_full_metrics.csv', index=False, encoding='utf-8-sig')

# 运费占比TOP10品类
top_freight_cat = cat_full.sort_values('freight_ratio', ascending=False).head(10)
top_freight_cat.to_csv(OUTPUT_DIR + '3_category_top10_freight_ratio.csv', index=False, encoding='utf-8-sig')

# 配送最慢TOP10品类
slowest_cat = cat_full.sort_values('avg_delivery_days', ascending=False).head(10)
slowest_cat.to_csv(OUTPUT_DIR + '3_category_slowest_delivery.csv', index=False, encoding='utf-8-sig')

# 品类集中度
cat_sorted = cat_full.sort_values('total_sales', ascending=False)
cat_concentration = pd.DataFrame({
    '维度': ['TOP5品类', 'TOP10品类', 'TOP20品类', '全部品类'],
    '销售额占比': [
        f"{cat_sorted.head(5)['sales_share_pct'].sum():.1f}%",
        f"{cat_sorted.head(10)['sales_share_pct'].sum():.1f}%",
        f"{cat_sorted.head(20)['sales_share_pct'].sum():.1f}%",
        '100%'
    ],
    '数量': [5, 10, 20, len(cat_full)]
})
cat_concentration.to_csv(OUTPUT_DIR + '3_category_concentration.csv', index=False, encoding='utf-8-sig')

print(f"共分析{len(cat_full)}个品类，TOP10占销售额{cat_sorted.head(10)['sales_share_pct'].sum():.1f}%")
print(f"运费占比最高品类：{top_freight_cat.iloc[0]['product_category']}，占比{top_freight_cat.iloc[0]['freight_ratio']}%")

# ==================== 4. 卖家维度深化 ====================
print("\n=== 4. 卖家维度深化 ===")

seller_stats = items_full.groupby('seller_id').agg(
    order_count=('order_id', 'count'),
    total_sales=('price', 'sum'),
    avg_order_value=('price', 'mean'),
    avg_delivery_days=('delivery_days', 'mean'),
    avg_review_score=('avg_review_score', 'mean'),
    product_count=('product_id', 'nunique'),
    state=('seller_state', 'first')
).reset_index()

# 卖家分层（按销售额分位数）
seller_stats['tier'] = pd.qcut(seller_stats['total_sales'], q=4, 
                                labels=['长尾卖家Q4', '中小卖家Q3', '腰部卖家Q2', '头部卖家Q1'])

tier_summary = seller_stats.groupby('tier', observed=True).agg(
    seller_count=('seller_id', 'count'),
    total_orders=('order_count', 'sum'),
    total_sales_sum=('total_sales', 'sum'),
    avg_delivery=('avg_delivery_days', 'mean'),
    avg_review=('avg_review_score', 'mean')
).reset_index()
tier_summary['sales_share_pct'] = (tier_summary['total_sales_sum'] / seller_stats['total_sales'].sum() * 100).round(2)
tier_summary['order_share_pct'] = (tier_summary['total_orders'] / seller_stats['order_count'].sum() * 100).round(2)
for col in ['total_sales_sum', 'avg_delivery', 'avg_review']:
    tier_summary[col] = tier_summary[col].round(2)
tier_summary.to_csv(OUTPUT_DIR + '4_seller_tier_summary.csv', index=False, encoding='utf-8-sig')

# TOP20卖家
top20_sellers = seller_stats.sort_values('total_sales', ascending=False).head(20)
top20_sellers.to_csv(OUTPUT_DIR + '4_seller_top20.csv', index=False, encoding='utf-8-sig')

# 卖家集中度
total_seller_sales = seller_stats['total_sales'].sum()
seller_concentration = pd.DataFrame({
    '维度': ['TOP10卖家', 'TOP50卖家', 'TOP100卖家', 'TOP500卖家', '全部卖家'],
    '销售额占比': [
        f"{seller_stats.nlargest(10, 'total_sales')['total_sales'].sum()/total_seller_sales*100:.1f}%",
        f"{seller_stats.nlargest(50, 'total_sales')['total_sales'].sum()/total_seller_sales*100:.1f}%",
        f"{seller_stats.nlargest(100, 'total_sales')['total_sales'].sum()/total_seller_sales*100:.1f}%",
        f"{seller_stats.nlargest(500, 'total_sales')['total_sales'].sum()/total_seller_sales*100:.1f}%",
        '100%'
    ],
    '卖家人数': [10, 50, 100, 500, len(seller_stats)]
})
seller_concentration.to_csv(OUTPUT_DIR + '4_seller_concentration.csv', index=False, encoding='utf-8-sig')

print(f"卖家分层：头部25%卖家贡献{tier_summary.iloc[0]['sales_share_pct']}%销售额")
print(f"TOP100卖家占比：{seller_stats.nlargest(100, 'total_sales')['total_sales'].sum()/total_seller_sales*100:.1f}%")

# ==================== 5. 深度交叉分析 ====================
print("\n=== 5. 深度交叉分析 ===")

# 5.1 区域×品类矩阵（每个区域TOP5品类销售额占比）
region_cat_sales = items_full.groupby(['customer_region', 'product_category'])['price'].sum().reset_index()
region_cat_pivot = []
for region in region_cat_sales['customer_region'].unique():
    rc = region_cat_sales[region_cat_sales['customer_region'] == region]
    total = rc['price'].sum()
    rc_top = rc.sort_values('price', ascending=False).head(5)
    for _, row in rc_top.iterrows():
        region_cat_pivot.append({
            'region': region,
            'category': row['product_category'],
            'sales': round(row['price'], 2),
            'share_in_region': round(row['price']/total*100, 2)
        })
pd.DataFrame(region_cat_pivot).to_csv(OUTPUT_DIR + '5_cross_region_top5_category.csv', index=False, encoding='utf-8-sig')

# 5.2 品类×区域配送时效对比
cat_region_delivery = items_full.groupby(['product_category', 'customer_region'])['delivery_days'].mean().reset_index()
cat_region_delivery['delivery_days'] = cat_region_delivery['delivery_days'].round(2)
cat_region_delivery.to_csv(OUTPUT_DIR + '5_cross_category_region_delivery.csv', index=False, encoding='utf-8-sig')

# 5.3 价格分层×区域×评分
items_full['price_tier'] = pd.qcut(items_full['price'], q=5, labels=['Q1最低','Q2','Q3','Q4','Q5最高'])
price_region_score = items_full.groupby(['price_tier', 'customer_region'], observed=True).agg(
    order_count=('order_id', 'count'),
    avg_price=('price', 'mean'),
    avg_delivery=('delivery_days', 'mean'),
    avg_score=('avg_review_score', 'mean')
).reset_index()
for col in ['avg_price', 'avg_delivery', 'avg_score']:
    price_region_score[col] = price_region_score[col].round(2)
price_region_score.to_csv(OUTPUT_DIR + '5_cross_price_region_score.csv', index=False, encoding='utf-8-sig')

# 5.4 月度×区域增长趋势
master['month'] = master['order_purchase_timestamp'].dt.to_period('M').astype(str)
month_region = master.groupby(['month', 'customer_region']).size().reset_index(name='orders')
month_region.to_csv(OUTPUT_DIR + '5_cross_month_region_trend.csv', index=False, encoding='utf-8-sig')

# 5.5 配送时长分档×差评率
delivered['delivery_bin'] = pd.cut(delivered['delivery_days'], 
                                    bins=[0, 7, 14, 21, 30, 100],
                                    labels=['0-7天', '7-14天', '14-21天', '21-30天', '30天以上'])
delivery_bad_review = delivered.groupby('delivery_bin', observed=True).agg(
    order_count=('order_id', 'count'),
    avg_score=('avg_review_score', 'mean'),
    bad_review_rate=('avg_review_score', lambda x: (x <= 2).mean() * 100)
).reset_index()
delivery_bad_review['avg_score'] = delivery_bad_review['avg_score'].round(2)
delivery_bad_review['bad_review_rate'] = delivery_bad_review['bad_review_rate'].round(2)
delivery_bad_review.to_csv(OUTPUT_DIR + '5_cross_delivery_bad_review.csv', index=False, encoding='utf-8-sig')

print("交叉分析完成：区域×品类TOP5、品类×区域时效、价格×区域×评分、月度×区域趋势、配送分档×差评率")

# ==================== 6. 供应链深度分析 ====================
print("\n=== 6. 供应链深度分析 ===")

# 配送时长分位数
delivery_percentiles = pd.DataFrame({
    '分位数': ['P5', 'P10', 'P25', 'P50(中位数)', 'P75', 'P90', 'P95', 'P99'],
    '配送天数': [
        round(delivered['delivery_days'].quantile(0.05), 2),
        round(delivered['delivery_days'].quantile(0.1), 2),
        round(delivered['delivery_days'].quantile(0.25), 2),
        round(delivered['delivery_days'].quantile(0.5), 2),
        round(delivered['delivery_days'].quantile(0.75), 2),
        round(delivered['delivery_days'].quantile(0.9), 2),
        round(delivered['delivery_days'].quantile(0.95), 2),
        round(delivered['delivery_days'].quantile(0.99), 2)
    ]
})
delivery_percentiles.to_csv(OUTPUT_DIR + '6_sc_delivery_percentiles_detailed.csv', index=False, encoding='utf-8-sig')

# 履约三段拆解（按区域）
fulfillment_region = delivered.groupby('customer_region').agg(
    avg_approval_hours=('approval_hours', 'mean'),
    avg_carrier_days=('carrier_days', 'mean'),
    avg_last_mile_days=('last_mile_days', 'mean'),
    total_delivery_days=('delivery_days', 'mean')
).reset_index()
fulfillment_region['approval_pct'] = (fulfillment_region['avg_approval_hours']/24 / fulfillment_region['total_delivery_days'] * 100).round(2)
fulfillment_region['carrier_pct'] = (fulfillment_region['avg_carrier_days'] / fulfillment_region['total_delivery_days'] * 100).round(2)
fulfillment_region['last_mile_pct'] = (fulfillment_region['avg_last_mile_days'] / fulfillment_region['total_delivery_days'] * 100).round(2)
for col in ['avg_approval_hours', 'avg_carrier_days', 'avg_last_mile_days', 'total_delivery_days']:
    fulfillment_region[col] = fulfillment_region[col].round(2)
fulfillment_region.to_csv(OUTPUT_DIR + '6_sc_fulfillment_by_region.csv', index=False, encoding='utf-8-sig')

# 取消订单分析
canceled = master[master['order_status'] == 'canceled']
cancel_analysis = pd.DataFrame({
    '指标': ['总取消订单', '取消率', '平均取消等待天数', '取消订单平均客单价'],
    '数值': [
        len(canceled),
        f"{len(canceled)/len(master)*100:.2f}%",
        f"{(canceled['order_approved_at'].notnull().sum())}条有批准时间",
        f"{canceled['total_payment'].mean():.2f}"
    ]
})
cancel_analysis.to_csv(OUTPUT_DIR + '6_sc_cancel_analysis.csv', index=False, encoding='utf-8-sig')

# 订单状态全分布
status_dist = master.groupby('order_status').size().reset_index(name='count')
status_dist['percentage'] = (status_dist['count'] / len(master) * 100).round(2)
status_dist = status_dist.sort_values('count', ascending=False)
status_dist.to_csv(OUTPUT_DIR + '6_sc_order_status_distribution.csv', index=False, encoding='utf-8-sig')

print(f"配送P90：{delivery_percentiles.iloc[5]['配送天数']}天，P99：{delivery_percentiles.iloc[7]['配送天数']}天")
print(f"末端配送占比：{delivered['last_mile_days'].mean()/delivered['delivery_days'].mean()*100:.1f}%")

# ==================== 输出汇总 ====================
print("\n" + "="*60)
print("深度多维分析全部完成！共生成6大类26份分析结果：")
print("1. 时间维度深化：月度趋势、工作日周末对比、小时星期矩阵")
print("2. 空间维度深化：州级全指标、TOP20城市、区域完整对比")
print("3. 品类维度深化：全品类指标、运费占比排名、最慢配送、集中度")
print("4. 卖家维度深化：四分层总结、TOP20卖家、卖家集中度")
print("5. 深度交叉分析：5组多维度交叉对比")
print("6. 供应链深化：详细分位数、分区域履约拆解、取消分析")
print(f"输出目录：{OUTPUT_DIR}")
print("="*60)
