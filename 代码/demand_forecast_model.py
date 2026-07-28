#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
巴西电商商品需求预测模型
包含：ARIMA时间序列、指数平滑、随机森林、梯度提升树
支持：总体预测、分品类预测、分区域预测
功能：多模型对比、网格搜索参数调优、自动选择最优模型
"""

import sys
sys.path.insert(0, './pylibs')
import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

# 切换到项目根目录（脚本位于代码/子目录）
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sklearn.model_selection import GridSearchCV
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing

# =============================================================================
# 1. 评估指标函数
# =============================================================================
def evaluate_model(y_true, y_pred):
    """计算评估指标：MAE、RMSE、MAPE"""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mape = np.mean(np.abs((y_true - y_pred) / (y_true + 1))) * 100  # +1避免除0错误
    return {'mae': mae, 'rmse': rmse, 'mape': mape}

# =============================================================================
# 2. 特征工程
# =============================================================================
def create_features(df):
    """
    创建时间序列预测特征
    所有滞后/滚动特征均shift(1)，仅使用历史数据，避免数据泄露
    """
    df = df.copy()
    
    # 时间日历特征
    df['year'] = df.index.year
    df['month'] = df.index.month
    df['day'] = df.index.day
    df['dayofweek'] = df.index.dayofweek
    df['dayofyear'] = df.index.dayofyear
    df['weekofyear'] = df.index.isocalendar().week.astype(int)
    df['quarter'] = df.index.quarter
    df['is_month_start'] = df.index.is_month_start.astype(int)
    df['is_month_end'] = df.index.is_month_end.astype(int)
    df['is_weekend'] = (df.index.dayofweek >= 5).astype(int)
    
    # 滞后特征：前N天的订单量
    for lag in [1, 2, 3, 7, 14, 30]:
        df[f'lag_{lag}'] = df['orders'].shift(lag)
    
    # 滚动窗口特征：过去N天的统计量（shift(1)避免用当天数据）
    for window in [3, 7, 14, 30]:
        df[f'rolling_mean_{window}'] = df['orders'].shift(1).rolling(window).mean()
        df[f'rolling_std_{window}'] = df['orders'].shift(1).rolling(window).std()
        df[f'rolling_min_{window}'] = df['orders'].shift(1).rolling(window).min()
        df[f'rolling_max_{window}'] = df['orders'].shift(1).rolling(window).max()
    
    # 去掉滞后特征导致的空值行
    return df.dropna()

# =============================================================================
# 3. 单序列预测（分品类分区域通用）
# =============================================================================
def forecast_single_series(series, series_name, forecast_days=30):
    """
    对单个时间序列训练多个模型，自动选择MAPE最低的最优模型
    返回：模型名称、最优分数、所有模型分数、测试集真实值、最优预测值
    """
    results = {}
    
    # 划分训练集/测试集：最后forecast_days天作为测试集
    train = series[:-forecast_days]
    test = series[-forecast_days:]
    
    # 训练数据不足60天直接返回
    if len(train) < 60:
        return None

    # ----------------------
    # 模型1: ARMA 自回归移动平均（d=0纯ARMA模型）
    # ----------------------
    try:
        model_arma = ARIMA(train, order=(5, 0, 1))  # d=0即为ARMA
        model_arma_fit = model_arma.fit()
        pred_arma = model_arma_fit.forecast(steps=forecast_days)
        results['ARMA'] = evaluate_model(test, pred_arma)
        results['ARMA']['pred'] = pred_arma
    except Exception as e:
        print(f"    ARMA 训练失败: {str(e)[:50]}")
    
    # ----------------------
    # 机器学习模型特征构建
    # ----------------------
    df_ml = pd.DataFrame({'orders': series})
    df_ml = create_features(df_ml)
    
    X = df_ml.drop('orders', axis=1)
    y = df_ml['orders']
    
    X_train = X.iloc[:-forecast_days]
    y_train = y.iloc[:-forecast_days]
    X_test = X.iloc[-forecast_days:]
    y_test = y.iloc[-forecast_days:]
    
    # 机器学习训练数据不足30条，仅用时间序列模型结果
    if len(X_train) < 30:
        best_model = min(results.items(), key=lambda x: x[1]['mape'])
        return {
            'name': series_name,
            'best_model': best_model[0],
            'best_score': best_model[1],
            'all_scores': {k: {kk: vv for kk, vv in v.items() if kk != 'pred'} for k, v in results.items()},
            'test': test,
            'best_pred': best_model[1]['pred']
        }

    # ----------------------
    # 模型3: 随机森林（网格搜索参数调优）
    # ----------------------
    try:
        param_grid_rf = {
            'n_estimators': [100, 200],
            'max_depth': [3, 5, 7],
            'min_samples_split': [2, 5]
        }
        rf = RandomForestRegressor(random_state=42, n_jobs=-1)
        grid_rf = GridSearchCV(rf, param_grid_rf, cv=3, scoring='neg_mean_absolute_error')
        grid_rf.fit(X_train, y_train)
        pred_rf = grid_rf.predict(X_test)
        results['RandomForest'] = evaluate_model(y_test, pred_rf)
        results['RandomForest']['pred'] = pred_rf
        results['RandomForest']['best_params'] = grid_rf.best_params_
        print(f"    RandomForest 训练完成, MAPE={results['RandomForest']['mape']:.2f}%, 最优参数: {grid_rf.best_params_}")
    except Exception as e:
        print(f"    RandomForest 训练失败: {str(e)[:50]}")
    
    # 梯度提升树已移除，仅保留ARMA和随机森林双模型对比
    
    # 自动选择MAPE最低的模型作为最优模型
    scores_only = {k: v for k, v in results.items() if 'mape' in v}
    if not scores_only:
        return None
    
    best_model_name = min(scores_only, key=lambda x: scores_only[x]['mape'])
    best_score = scores_only[best_model_name]
    
    return {
        'name': series_name,
        'best_model': best_model_name,
        'best_score': best_score,
        'all_scores': {k: {kk: vv for kk, vv in v.items() if kk != 'pred'} for k, v in results.items()},
        'test': test,
        'best_pred': results[best_model_name]['pred']
    }

# =============================================================================
# 主程序
# =============================================================================
if __name__ == '__main__':
    print("=" * 60)
    print("巴西电商需求预测模型 - 多模型对比与参数调优")
    print("=" * 60)
    
    # ----------------------
    # 数据加载与预处理
    # ----------------------
    print("\n[1/5] 加载并预处理数据...")
    df = pd.read_csv('test_clean_output/master_analysis.csv')
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    df['date'] = df['order_purchase_timestamp'].dt.date
    df = df[df['order_status'] == 'delivered'].copy()
    
    # 关联商品品类信息
    items = pd.read_csv('test_clean_output/order_items_detail.csv')
    items = items[['order_id', 'product_category']].drop_duplicates(subset=['order_id'])
    df = df.merge(items, on='order_id', how='left')
    df['product_category'] = df['product_category'].fillna('unknown')
    
    # ----------------------
    # 总体日订单量预测
    # ----------------------
    print("\n[2/5] 训练总体需求预测模型...")
    daily = df.groupby('date').size()
    daily.index = pd.to_datetime(daily.index)
    daily = daily.asfreq('D', fill_value=0).sort_index()  # 缺失日期补0
    
    overall_result = forecast_single_series(daily, '总体')
    print(f"\n总体最优模型: {overall_result['best_model']}")
    print(f"总体MAE: {overall_result['best_score']['mae']:.2f}单/天, RMSE: {overall_result['best_score']['rmse']:.2f}, MAPE: {overall_result['best_score']['mape']:.2f}%")
    print("\n各模型效果对比:")
    for model_name, score in overall_result['all_scores'].items():
        print(f"  {model_name:25s} | MAE={score['mae']:6.2f} | MAPE={score['mape']:6.2f}%")
    
    # ----------------------
    # TOP10品类预测
    # ----------------------
    print("\n[3/5] 训练分品类需求预测模型...")
    top_categories = df['product_category'].value_counts().head(10).index.tolist()
    category_results = []
    
    for cat in top_categories:
        print(f"  训练品类: {cat}")
        cat_data = df[df['product_category'] == cat]
        cat_daily = cat_data.groupby('date').size()
        cat_daily.index = pd.to_datetime(cat_daily.index)
        cat_daily = cat_daily.asfreq('D', fill_value=0).sort_index()
        
        res = forecast_single_series(cat_daily, cat)
        if res:
            category_results.append(res)
    
    # ----------------------
    # 分区域预测
    # ----------------------
    print("\n[4/5] 训练分区域需求预测模型...")
    regions = df['customer_region'].unique()
    region_results = []
    
    for region in regions:
        print(f"  训练区域: {region}")
        reg_data = df[df['customer_region'] == region]
        reg_daily = reg_data.groupby('date').size()
        reg_daily.index = pd.to_datetime(reg_daily.index)
        reg_daily = reg_daily.asfreq('D', fill_value=0).sort_index()
        
        res = forecast_single_series(reg_daily, region)
        if res:
            region_results.append(res)
    
    # ----------------------
    # 保存所有结果
    # ----------------------
    print("\n[5/5] 保存结果文件...")
    
    # 1. 总体模型对比结果
    overall_comp = []
    for model_name, score in overall_result['all_scores'].items():
        overall_comp.append({
            'model': model_name,
            'mae': score['mae'],
            'rmse': score['rmse'],
            'mape': score['mape']
        })
    pd.DataFrame(overall_comp).to_csv('model_comparison.csv', index=False, encoding='utf-8-sig')
    
    # 2. 分品类预测结果
    cat_df = []
    for res in category_results:
        cat_df.append({
            'category': res['name'],
            'best_model': res['best_model'],
            'mae': res['best_score']['mae'],
            'rmse': res['best_score']['rmse'],
            'mape': res['best_score']['mape']
        })
    pd.DataFrame(cat_df).to_csv('category_forecast_results.csv', index=False, encoding='utf-8-sig')
    
    # 3. 分区域预测结果
    reg_df = []
    for res in region_results:
        reg_df.append({
            'region': res['name'],
            'best_model': res['best_model'],
            'mae': res['best_score']['mae'],
            'rmse': res['best_score']['rmse'],
            'mape': res['best_score']['mape']
        })
    pd.DataFrame(reg_df).to_csv('region_forecast_results.csv', index=False, encoding='utf-8-sig')
    
    # 4. 测试集预测结果
    pred_df = pd.DataFrame({
        'date': overall_result['test'].index,
        'actual': overall_result['test'].values,
        'predicted': overall_result['best_pred']
    })
    pred_df.to_csv('demand_forecast_results.csv', index=False, encoding='utf-8-sig')
    
    print("\n" + "=" * 60)
    print("所有模型训练完成！")
    print(f"总体最优模型: {overall_result['best_model']}")
    print(f"总体测试集MAPE: {overall_result['best_score']['mape']:.2f}%")
    print("结果文件已保存至当前目录")
    print("=" * 60)
