# 核心代码

4个Python脚本，按顺序运行即可完成全流程分析。

## 运行顺序

```
python3 data_cleaning_test.py       # 第一步：数据清洗与特征工程
python3 deep_eda_analysis.py        # 第二步：6大类深度多维分析
python3 demand_forecast_model.py    # 第三步：需求预测双模型
python3 create_ppt_beautify_v2.py   # 第四步：生成最终美化版PPT
```

## 脚本说明

| 脚本 | 功能 | 输出 |
|------|------|------|
| data_cleaning_test.py | 9张原始表清洗、去重、缺失值填充、异常值标记、19个衍生字段 | test_clean_output/ （14个CSV） |
| deep_eda_analysis.py | 时间/空间/品类/卖家/交叉/供应链6大类23份分析 | deep_analysis/ （23份CSV） |
| demand_forecast_model.py | ARMA+随机森林双模型，网格搜索调优，总体/分品类/分区域预测 | model_results/ （4个CSV） |
| create_ppt_beautify_v2.py | 读取所有分析结果，自动排版生成16页美化PPT | 根目录PPT文件 |

## 环境依赖

- Python 3.x
- pandas、numpy
- scikit-learn
- statsmodels
- python-pptx
