import sys
sys.path.insert(0, './pylibs')
import pandas as pd
import numpy as np
import os

# 切换到项目根目录（脚本位于代码/子目录）
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ==================== 配置路径 ====================
RAW_DATA_PATH = './'
OUTPUT_PATH = './test_clean_output/'
os.makedirs(OUTPUT_PATH, exist_ok=True)


# ==================== 1. 读取原始数据 ====================
print("正在读取原始数据...")
customers = pd.read_csv(RAW_DATA_PATH + 'customers_dataset.csv')
geolocation = pd.read_csv(RAW_DATA_PATH + 'geolocation_dataset.csv')
order_payments = pd.read_csv(RAW_DATA_PATH + 'order_payments_dataset.csv')
order_items = pd.read_csv(RAW_DATA_PATH + 'order_items_dataset.csv')
order_reviews = pd.read_csv(RAW_DATA_PATH + 'order_reviews_dataset.csv')
orders = pd.read_csv(RAW_DATA_PATH + 'orders_dataset.csv')
products = pd.read_csv(RAW_DATA_PATH + 'products_dataset.csv')
sellers = pd.read_csv(RAW_DATA_PATH + 'sellers_dataset.csv')
category_trans = pd.read_csv(RAW_DATA_PATH + 'product_category_name_translation.csv')
print("原始数据读取完成")


# ==================== 2. 重复值处理 ====================
print("\n正在处理重复值...")
geo_before = len(geolocation)
geolocation = geolocation.drop_duplicates(
    subset=['geolocation_zip_code_prefix', 'geolocation_lat', 'geolocation_lng'],
    keep='first'
)
print(f"地理表去重：{geo_before} → {len(geolocation)}，删除 {geo_before - len(geolocation)} 条重复")

review_before = len(order_reviews)
order_reviews = order_reviews.sort_values('review_creation_date').drop_duplicates(
    subset=['review_id'], keep='last'
)
print(f"评价表去重：{review_before} → {len(order_reviews)}，删除 {review_before - len(order_reviews)} 条重复")


# ==================== 3. 缺失值处理 ====================
print("\n正在处理缺失值...")
products['product_category_name'] = products['product_category_name'].fillna('unknown')

num_cols = ['product_name_lenght', 'product_description_lenght',
            'product_photos_qty', 'product_weight_g',
            'product_length_cm', 'product_height_cm', 'product_width_cm']
for col in num_cols:
    missing = products[col].isnull().sum()
    products[col] = products[col].fillna(products[col].median())
    print(f"产品表 {col}：填充 {missing} 条缺失值")

order_reviews['has_comment'] = order_reviews['review_comment_message'].notnull().astype(int)


# ==================== 4. 异常值识别（IQR法） ====================
print("\n正在识别异常值...")
def detect_outliers_iqr(df, col):
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    return ((df[col] < lower) | (df[col] > upper)).astype(int)

order_items['is_price_outlier'] = detect_outliers_iqr(order_items, 'price')
order_items['is_freight_outlier'] = detect_outliers_iqr(order_items, 'freight_value')
products['is_weight_outlier'] = detect_outliers_iqr(products, 'product_weight_g')

print(f"价格异常：{order_items['is_price_outlier'].sum()} 条，占比 {order_items['is_price_outlier'].mean()*100:.2f}%")
print(f"运费异常：{order_items['is_freight_outlier'].sum()} 条，占比 {order_items['is_freight_outlier'].mean()*100:.2f}%")
print(f"重量异常：{products['is_weight_outlier'].sum()} 条，占比 {products['is_weight_outlier'].mean()*100:.2f}%")


# ==================== 5. 格式统一与逻辑校验 ====================
print("\n正在统一格式与逻辑校验...")
time_cols = ['order_purchase_timestamp', 'order_approved_at',
             'order_delivered_carrier_date', 'order_delivered_customer_date',
             'order_estimated_delivery_date']
for col in time_cols:
    orders[col] = pd.to_datetime(orders[col])

customers['customer_state'] = customers['customer_state'].str.upper()
sellers['seller_state'] = sellers['seller_state'].str.upper()

invalid = orders[orders['order_delivered_customer_date'] < orders['order_purchase_timestamp']]
print(f"逻辑异常订单（配送早于下单）：{len(invalid)} 条")


# ==================== 6. 多表关联构建分析宽表 ====================
print("\n正在构建分析数据集...")

payments_agg = order_payments.groupby('order_id').agg(
    total_payment=('payment_value', 'sum'),
    payment_types=('payment_type', lambda x: ','.join(x.unique())),
    payment_installments=('payment_installments', 'max')
).reset_index()

reviews_agg = order_reviews.groupby('order_id').agg(
    avg_review_score=('review_score', 'mean'),
    has_comment=('has_comment', 'max')
).reset_index()

master = orders.merge(customers, on='customer_id', how='left') \
               .merge(payments_agg, on='order_id', how='left') \
               .merge(reviews_agg, on='order_id', how='left')

items_full = order_items.merge(products, on='product_id', how='left') \
                        .merge(sellers, on='seller_id', how='left') \
                        .merge(category_trans, on='product_category_name', how='left')
items_full.rename(columns={'product_category_name_english': 'product_category'}, inplace=True)


# ==================== 7. 衍生特征工程 ====================
print("\n正在生成衍生字段...")

master['order_year'] = master['order_purchase_timestamp'].dt.year
master['order_month'] = master['order_purchase_timestamp'].dt.month
master['order_ym'] = master['order_purchase_timestamp'].dt.to_period('M').astype(str)
master['order_quarter'] = master['order_purchase_timestamp'].dt.quarter
master['order_weekday'] = master['order_purchase_timestamp'].dt.dayofweek
master['order_hour'] = master['order_purchase_timestamp'].dt.hour
master['is_weekend'] = (master['order_weekday'] >= 5).astype(int)

master['delivery_days'] = (master['order_delivered_customer_date'] -
                           master['order_purchase_timestamp']).dt.total_seconds() / 86400
master['delivery_delay_days'] = (master['order_delivered_customer_date'] -
                                 master['order_estimated_delivery_date']).dt.total_seconds() / 86400
master['is_on_time'] = (master['delivery_delay_days'] <= 0).astype(int)

master['approval_hours'] = (master['order_approved_at'] -
                            master['order_purchase_timestamp']).dt.total_seconds() / 3600
master['carrier_days'] = (master['order_delivered_carrier_date'] -
                          master['order_approved_at']).dt.total_seconds() / 86400
master['last_mile_days'] = (master['order_delivered_customer_date'] -
                            master['order_delivered_carrier_date']).dt.total_seconds() / 86400

region_map = {
    'SP': 'Southeast', 'RJ': 'Southeast', 'MG': 'Southeast', 'ES': 'Southeast',
    'RS': 'South', 'SC': 'South', 'PR': 'South',
    'BA': 'Northeast', 'PE': 'Northeast', 'CE': 'Northeast', 'RN': 'Northeast',
    'PB': 'Northeast', 'MA': 'Northeast', 'PI': 'Northeast', 'AL': 'Northeast', 'SE': 'Northeast',
    'DF': 'Central-West', 'GO': 'Central-West', 'MT': 'Central-West', 'MS': 'Central-West',
    'AM': 'North', 'PA': 'North', 'RO': 'North', 'AC': 'North', 'RR': 'North', 'AP': 'North', 'TO': 'North'
}
master['customer_region'] = master['customer_state'].map(region_map)

items_full['product_volume_cm3'] = (items_full['product_length_cm'] *
                                    items_full['product_height_cm'] *
                                    items_full['product_width_cm'])
items_full['freight_ratio'] = items_full['freight_value'] / items_full['price']


# ==================== 8. 输出结果 ====================
print("\n正在输出清洗后文件...")
master.to_csv(OUTPUT_PATH + 'master_analysis.csv', index=False)
items_full.to_csv(OUTPUT_PATH + 'order_items_detail.csv', index=False)

geo_agg = geolocation.groupby('geolocation_zip_code_prefix').agg(
    lat_mean=('geolocation_lat', 'mean'),
    lng_mean=('geolocation_lng', 'mean'),
    city=('geolocation_city', 'first'),
    state=('geolocation_state', 'first')
).reset_index()
geo_agg.to_csv(OUTPUT_PATH + 'geolocation_agg.csv', index=False)

category_summary = items_full.groupby('product_category').agg(
    order_count=('order_id', 'count'),
    total_sales=('price', 'sum'),
    avg_price=('price', 'mean'),
    avg_freight=('freight_value', 'mean')
).sort_values('total_sales', ascending=False).reset_index()
category_summary.to_csv(OUTPUT_PATH + 'category_summary.csv', index=False)

seller_summary = items_full.groupby('seller_id').agg(
    order_count=('order_id', 'count'),
    total_sales=('price', 'sum'),
).sort_values('total_sales', ascending=False).reset_index()
seller_summary.to_csv(OUTPUT_PATH + 'seller_summary.csv', index=False)

print("\n" + "="*50)
print("清洗全部完成！")
print(f"主分析表：{len(master)} 行 × {len(master.columns)} 列")
print(f"订单明细表：{len(items_full)} 行 × {len(items_full.columns)} 列")
print(f"地理聚合表：{len(geo_agg)} 行")
print(f"品类汇总表：{len(category_summary)} 行")
print(f"卖家汇总表：{len(seller_summary)} 行")
print(f"输出目录：{OUTPUT_PATH}")
print("="*50)
