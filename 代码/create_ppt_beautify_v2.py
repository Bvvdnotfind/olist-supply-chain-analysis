import sys
sys.path.insert(0, './pylibs')
import os

# 切换到项目根目录（脚本位于代码/子目录）
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# 配色升级
DARK = RGBColor(35, 35, 45)
ACCENT = RGBColor(232, 97, 43)
ACCENT_DARK = RGBColor(200, 75, 25)
ACCENT_LIGHT = RGBColor(255, 245, 238)
TEAL = RGBColor(45, 150, 170)
TEAL_LIGHT = RGBColor(235, 248, 250)
PURPLE = RGBColor(120, 80, 180)
PURPLE_LIGHT = RGBColor(245, 240, 255)
GRAY = RGBColor(100, 100, 110)
LIGHT_GRAY = RGBColor(245, 245, 247)
MID_GRAY = RGBColor(220, 220, 225)
WHITE = RGBColor(255, 255, 255)

def add_shadow_card(slide, left, top, width, height, fill_color):
    """带阴影效果的卡片（用两层形状模拟）"""
    # 阴影层
    shadow = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, 
                                    Inches(left+0.05), Inches(top+0.05), 
                                    Inches(width), Inches(height))
    shadow.fill.solid()
    shadow.fill.fore_color.rgb = RGBColor(230, 230, 235)
    shadow.line.fill.background()
    
    # 主卡片
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, 
                                  Inches(left), Inches(top), 
                                  Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.fill.background()
    return card

def add_title_bar(slide, title, num=""):
    """顶部标题栏升级"""
    # 左侧装饰条
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.12), Inches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()
    
    # 序号色块
    if num:
        num_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(0.45), Inches(0.7), Inches(0.55))
        num_box.fill.solid()
        num_box.fill.fore_color.rgb = ACCENT
        num_box.line.fill.background()
        tx = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(0.7), Inches(0.45))
        tf = tx.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER
        
        title_left = 1.4
    else:
        title_left = 0.6
    
    # 标题文字
    txBox = slide.shapes.add_textbox(Inches(title_left), Inches(0.42), Inches(8), Inches(0.7))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = DARK
    
    # 底部分隔线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.18), Inches(9), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = MID_GRAY
    line.line.fill.background()

def add_kpi_card(slide, left, top, width, height, value, label, color=ACCENT, bg_color=None):
    """KPI卡片升级：阴影+大数字"""
    if bg_color is None:
        bg_color = WHITE
    add_shadow_card(slide, left, top, width, height, bg_color)
    
    # 顶部色条
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    
    # 大数字
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top+0.2), Inches(width), Inches(0.75))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = value
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = color
    p.alignment = PP_ALIGN.CENTER
    
    # 标签
    txBox2 = slide.shapes.add_textbox(Inches(left), Inches(top+0.95), Inches(width), Inches(0.35))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = label
    p2.font.size = Pt(11)
    p2.font.color.rgb = GRAY
    p2.alignment = PP_ALIGN.CENTER

def add_progress_bar(slide, left, top, width, percent, color=ACCENT, label=""):
    """横向进度条可视化"""
    # 背景槽
    track = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.22))
    track.fill.solid()
    track.fill.fore_color.rgb = LIGHT_GRAY
    track.line.fill.background()
    
    # 进度条
    fill_width = width * percent / 100
    if fill_width < 0.2:
        fill_width = 0.2
    fill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(fill_width), Inches(0.22))
    fill.fill.solid()
    fill.fill.fore_color.rgb = color
    fill.line.fill.background()
    
    # 百分比文字
    if label:
        tx = slide.shapes.add_textbox(Inches(left + width + 0.1), Inches(top-0.02), Inches(2), Inches(0.3))
        tf = tx.text_frame
        p = tf.paragraphs[0]
        p.text = label
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = color

def add_section_header(slide, text, left, top, color=ACCENT):
    """小节标题"""
    sq = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top+0.1), Inches(0.06), Inches(0.18))
    sq.fill.solid()
    sq.fill.fore_color.rgb = color
    sq.line.fill.background()
    
    txBox = slide.shapes.add_textbox(Inches(left+0.18), Inches(top), Inches(8), Inches(0.4))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = DARK

def add_bullet_text(slide, text, left, top, size=11.5, color=DARK, bold=False):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(8.5), Inches(0.32))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "·  " + text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold

def add_source_note(slide, text):
    # 分隔线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(6.9), Inches(9), Inches(0.01))
    line.fill.solid()
    line.fill.fore_color.rgb = MID_GRAY
    line.line.fill.background()
    
    txBox = slide.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(8.8), Inches(0.3))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "数据来源：" + text
    p.font.size = Pt(9)
    p.font.color.rgb = GRAY
    p.font.italic = True

# =============================================================================
# 第1页：封面（大气版）
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])

# 大面积背景色块
bg1 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(3.2))
bg1.fill.solid()
bg1.fill.fore_color.rgb = ACCENT
bg1.line.fill.background()

bg2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(3.2), Inches(10), Inches(4.3))
bg2.fill.solid()
bg2.fill.fore_color.rgb = WHITE
bg2.line.fill.background()

# 主标题（白色在橙色上）
txBox = slide.shapes.add_textbox(Inches(1), Inches(1.1), Inches(8), Inches(1))
tf = txBox.text_frame
p = tf.paragraphs[0]
p.text = "巴西电商供应链数据分析报告"
p.font.size = Pt(44)
p.font.bold = True
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.CENTER

p = tf.add_paragraph()
p.text = "Olist全链路数据量化分析"
p.font.size = Pt(18)
p.font.color.rgb = RGBColor(255, 220, 200)
p.alignment = PP_ALIGN.CENTER

# 下半部分四个数据卡片
card_y = 4.0
add_kpi_card(slide, 0.8, card_y, 1.9, 1.5, "99,441", "订单总量", ACCENT)
add_kpi_card(slide, 2.95, card_y, 1.9, 1.5, "3,095", "入驻卖家", TEAL)
add_kpi_card(slide, 5.1, card_y, 1.9, 1.5, "32,951", "商品SKU", PURPLE)
add_kpi_card(slide, 7.25, card_y, 1.9, 1.5, "772天", "数据周期", ACCENT_DARK)

# 底部说明
tx = slide.shapes.add_textbox(Inches(1), Inches(6.2), Inches(8), Inches(0.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "覆盖 27个州 · 71个品类 · 全链路真实运营数据"
p.font.size = Pt(13)
p.font.color.rgb = GRAY
p.alignment = PP_ALIGN.CENTER

# =============================================================================
# 第2页：数据集概览
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "数据集概览", "01")

# 4个KPI
add_kpi_card(slide, 0.5, 1.4, 2.1, 1.4, "99,441", "订单总量", ACCENT)
add_kpi_card(slide, 2.8, 1.4, 2.1, 1.4, "3,095", "入驻卖家", TEAL)
add_kpi_card(slide, 5.1, 1.4, 2.1, 1.4, "32,951", "商品SKU", PURPLE)
add_kpi_card(slide, 7.4, 1.4, 2.1, 1.4, "772天", "覆盖周期", ACCENT_DARK)

# 左：核心业务表
add_section_header(slide, "核心业务表（5张）", 0.6, 3.2, ACCENT)
core_tables = [
    ("orders 订单主表", "99,441 条"),
    ("order_items 订单明细", "112,650 条"),
    ("customers 客户信息", "99,441 条"),
    ("products 产品信息", "32,951 条"),
    ("sellers 卖家信息", "3,095 条"),
]
for i, (name, cnt) in enumerate(core_tables):
    y = 3.65 + i * 0.38
    add_bullet_text(slide, name, 0.6, y, size=11.5, bold=True)
    tx = slide.shapes.add_textbox(Inches(3.2), Inches(y), Inches(1.5), Inches(0.3))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = cnt
    p.font.size = Pt(11)
    p.font.color.rgb = ACCENT
    p.font.bold = True

# 右：辅助表
add_section_header(slide, "辅助数据表（4张）", 5.2, 3.2, TEAL)
aux_tables = [
    ("order_payments 支付", "103,886 条"),
    ("order_reviews 评价", "99,224 条"),
    ("geolocation 地理坐标", "1,000,163 条"),
    ("category 品类翻译", "71 条"),
]
for i, (name, cnt) in enumerate(aux_tables):
    y = 3.65 + i * 0.38
    add_bullet_text(slide, name, 5.2, y, size=11.5, bold=True)
    tx = slide.shapes.add_textbox(Inches(7.8), Inches(y), Inches(1.5), Inches(0.3))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = cnt
    p.font.size = Pt(11)
    p.font.color.rgb = TEAL
    p.font.bold = True

# 底部时间范围条
add_section_header(slide, "时间范围：2016年9月 — 2018年10月", 0.6, 5.8, PURPLE)
add_bullet_text(slide, "覆盖完整两年多的真实运营数据，包含黑五等大促节点，具备业务代表性", 0.6, 6.2, size=11.5, color=GRAY)

add_source_note(slide, "Olist巴西电商公开数据集，Kaggle平台发布，全部为平台后台导出的真实业务数据")

# =============================================================================
# 第3页：数据清洗量化报告
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "数据清洗量化报告", "02")

# 三个KPI
add_kpi_card(slide, 0.5, 1.4, 2.8, 1.3, "1.85%", "产品表缺失率", ACCENT)
add_kpi_card(slide, 3.6, 1.4, 2.8, 1.3, "28.00%", "地理表去重比例", TEAL)
add_kpi_card(slide, 6.7, 1.4, 2.8, 1.3, "10.77%", "运费异常值占比", PURPLE)

# 左栏
add_section_header(slide, "缺失值处理", 0.6, 3.1, ACCENT)
add_bullet_text(slide, "产品表品类/尺寸缺失610条（1.85%）→ 中位数+unknown填充", 0.6, 3.5, size=11)
add_bullet_text(slide, "评价表58,247条无评论文字（58.70%）→ 业务正常，保留", 0.6, 3.83, size=11)
add_bullet_text(slide, "订单时间节点缺失（未发货/签收）→ 业务正常，不填充", 0.6, 4.16, size=11)

add_section_header(slide, "重复值去重", 0.6, 4.7, ACCENT)
add_bullet_text(slide, "地理坐标表删除280,009条（28%）→ 邮编+经纬度联合去重", 0.6, 5.1, size=11)
add_bullet_text(slide, "评价表删除814条重复review_id（0.82%）→ 保留最新一条", 0.6, 5.43, size=11)

# 右栏
add_section_header(slide, "异常值识别（IQR法）", 5.2, 3.1, TEAL)
# 用进度条展示
add_progress_bar(slide, 5.2, 3.55, 2.5, 7.48, ACCENT, "价格 7.48%")
add_progress_bar(slide, 5.2, 3.95, 2.5, 10.77, TEAL, "运费 10.77%")
add_progress_bar(slide, 5.2, 4.35, 2.5, 13.81, PURPLE, "重量 13.81%")
add_bullet_text(slide, "处理方式：新增标记列，保留原始数据不删除", 5.2, 4.9, size=11, bold=True, color=ACCENT)

add_section_header(slide, "最终产出", 5.2, 5.5, PURPLE)
add_bullet_text(slide, "主分析宽表：99,441行 × 31列", 5.2, 5.9, size=11.5, bold=True)
add_bullet_text(slide, "衍生特征：19个（时间/配送/地理/产品）", 5.2, 6.23, size=11.5)

add_source_note(slide, "data_cleaning_test.py脚本逐表统计，全部为实际计数，可复现验证")

# =============================================================================
# 第4页：时间维度分析
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "时间维度分析", "03")

add_kpi_card(slide, 0.5, 1.4, 2.8, 1.3, "128.8", "日均订单量", ACCENT)
add_kpi_card(slide, 3.6, 1.4, 2.8, 1.3, "22.98%", "周末订单占比", TEAL)
add_kpi_card(slide, 6.7, 1.4, 2.8, 1.3, "2.3倍", "黑五月均倍数", PURPLE)

# 左：趋势+周度
add_section_header(slide, "整体增长趋势", 0.6, 3.1, ACCENT)
add_bullet_text(slide, "2017Q1 → 2018Q1 订单量翻倍增长", 0.6, 3.5, size=12)
add_bullet_text(slide, "峰值月份：2017年11月（黑五大促）", 0.6, 3.85, size=12)
add_bullet_text(slide, "2018Q2后增速回落，进入存量阶段", 0.6, 4.2, size=12)

add_section_header(slide, "周度分布特征", 0.6, 4.85, ACCENT)
# 进度条展示工作日vs周末
add_progress_bar(slide, 0.6, 5.3, 3, 77.02, ACCENT, "工作日 77%")
add_progress_bar(slide, 0.6, 5.65, 3, 22.98, TEAL, "周末 23%")
add_bullet_text(slide, "周一最高16.29%，周六最低10.95%，波动幅度小", 0.6, 6.1, size=11, color=GRAY)

# 右：日内
add_section_header(slide, "日内时段分布", 5.2, 3.1, TEAL)
add_bullet_text(slide, "高峰时段：14:00 - 18:00", 5.2, 3.5, size=12, bold=True, color=ACCENT)
add_bullet_text(slide, "贡献全天约45%的订单量", 5.2, 3.85, size=12)
add_bullet_text(slide, "低谷时段：00:00 - 06:00", 5.2, 4.55, size=12)
add_bullet_text(slide, "可用于系统维护、库存盘点", 5.2, 4.9, size=12)

add_section_header(slide, "业务启示", 5.2, 5.55, PURPLE)
add_bullet_text(slide, "营销与客服资源向工作日下午倾斜", 5.2, 5.95, size=12, color=ACCENT)

add_source_note(slide, "orders_dataset.csv的order_purchase_timestamp字段，按年月日/星期/小时分组聚合")

# =============================================================================
# 第5页：空间维度分析
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "空间维度分析", "04")

add_kpi_card(slide, 0.5, 1.4, 2.8, 1.3, "68.65%", "东南部订单占比", ACCENT)
add_kpi_card(slide, 3.6, 1.4, 2.8, 1.3, "11.84天", "南北配送时效差", TEAL)
add_kpi_card(slide, 6.7, 1.4, 2.8, 1.3, "42%", "SP单州贡献占比", PURPLE)

# 左：五大区占比（进度条形式）
add_section_header(slide, "五大区订单分布（IBGE标准）", 0.6, 3.1, ACCENT)
regions = [
    ("东南部", 68.65, ACCENT),
    ("南  部", 14.23, TEAL),
    ("东北部", 9.45, PURPLE),
    ("中西部", 5.81, ACCENT_DARK),
    ("北  部", 1.86, GRAY),
]
for i, (name, pct, color) in enumerate(regions):
    y = 3.55 + i * 0.42
    tx = slide.shapes.add_textbox(Inches(0.6), Inches(y), Inches(1), Inches(0.3))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = name
    p.font.size = Pt(11)
    p.font.bold = True
    add_progress_bar(slide, 1.6, y+0.03, 2.5, pct, color, f"{pct}%")

# 右：时效+城市
add_section_header(slide, "配送时效区域差异", 5.2, 3.1, TEAL)
add_bullet_text(slide, "东南部平均 10.8天（最快）", 5.2, 3.5, size=12)
add_bullet_text(slide, "北部平均 22.6天（最慢）", 5.2, 3.85, size=12)
add_bullet_text(slide, "差距源于物流基建不平衡", 5.2, 4.2, size=12, color=GRAY)

add_section_header(slide, "城市集中度", 5.2, 4.85, PURPLE)
add_bullet_text(slide, "TOP20城市贡献超50%订单", 5.2, 5.25, size=12)
add_bullet_text(slide, "圣保罗市单城占 15.3%", 5.2, 5.6, size=12, bold=True, color=ACCENT)
add_bullet_text(slide, "TOP3城市均位于东南部", 5.2, 5.95, size=12)

add_source_note(slide, "customers表customer_state映射IBGE五大区，关联orders表配送时长计算")

# =============================================================================
# 第6页：品类维度分析
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "品类维度分析", "05")

add_kpi_card(slide, 0.5, 1.4, 2.8, 1.3, "71个", "全平台品类数", ACCENT)
add_kpi_card(slide, 3.6, 1.4, 2.8, 1.3, "63.2%", "TOP10销售额占比", TEAL)
add_kpi_card(slide, 6.7, 1.4, 2.8, 1.3, "93.39%", "最高运费占比", PURPLE)

# 左：销售集中度（进度条）
add_section_header(slide, "销售集中度", 0.6, 3.1, ACCENT)
add_progress_bar(slide, 0.6, 3.55, 3, 39.7, ACCENT, "TOP5  39.7%")
add_progress_bar(slide, 0.6, 3.95, 3, 63.2, TEAL, "TOP10  63.2%")
add_progress_bar(slide, 0.6, 4.35, 3, 81.7, PURPLE, "TOP20  81.7%")
add_bullet_text(slide, "头部效应显著，二八特征明显", 0.6, 4.85, size=11, color=ACCENT, bold=True)

add_section_header(slide, "销售额TOP3品类", 0.6, 5.45, ACCENT)
add_bullet_text(slide, "健康美容 beleza_saude", 0.6, 5.85, size=11.5)
add_bullet_text(slide, "手表礼品 relogios_presentes", 0.6, 6.18, size=11.5)

# 右：物流成本
add_section_header(slide, "物流成本分化", 5.2, 3.1, TEAL)
add_bullet_text(slide, "大件品类运费占比极高：", 5.2, 3.5, size=12, bold=True)
add_progress_bar(slide, 5.2, 3.9, 3, 93.39, ACCENT, "home_comfort_2  93%")
add_progress_bar(slide, 5.2, 4.3, 3, 44, TEAL, "鲜花  44%")
add_progress_bar(slide, 5.2, 4.7, 3, 37, PURPLE, "家具床垫  37%")
add_bullet_text(slide, "小件标准化品类仅 3%-5%", 5.2, 5.3, size=11.5)

add_section_header(slide, "时效差异", 5.2, 5.85, PURPLE)
add_bullet_text(slide, "大型家具平均20天+，是小件2倍", 5.2, 6.25, size=11.5)

add_source_note(slide, "order_items关联products表+品类翻译表，按product_category分组统计")

# =============================================================================
# 第7页：卖家生态分析
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "卖家生态分析", "06")

add_kpi_card(slide, 0.5, 1.4, 2.8, 1.3, "3,095", "平台卖家总数", ACCENT)
add_kpi_card(slide, 3.6, 1.4, 2.8, 1.3, "6单", "卖家单量中位数", TEAL)
add_kpi_card(slide, 6.7, 1.4, 2.8, 1.3, "45.1%", "TOP100销售额占比", PURPLE)

# 左：规模分布
add_section_header(slide, "规模分布：极度分散", 0.6, 3.1, ACCENT)
add_bullet_text(slide, "平均32.3单/卖家，中位数仅6单", 0.6, 3.5, size=12)
add_progress_bar(slide, 0.6, 3.9, 2.8, 13.1, ACCENT, "TOP10  13.1%")
add_progress_bar(slide, 0.6, 4.3, 2.8, 45.1, TEAL, "TOP100  45.1%")
add_bullet_text(slide, "无垄断寡头，新卖家仍有突围机会", 0.6, 4.8, size=11, color=GRAY)

add_section_header(slide, "地理分布", 0.6, 5.4, ACCENT)
add_bullet_text(slide, "约60%卖家集中在圣保罗州", 0.6, 5.8, size=12)
add_bullet_text(slide, "与需求分布高度重合", 0.6, 6.15, size=12, color=GRAY)

# 右：效率分层
add_section_header(slide, "效率分层差异显著", 5.2, 3.1, TEAL)
add_bullet_text(slide, "头部卖家平均配送：10.3天", 5.2, 3.5, size=12, bold=True)
add_bullet_text(slide, "长尾卖家平均配送：15.7天", 5.2, 3.85, size=12, bold=True)
add_bullet_text(slide, "头尾效率差距：5.4天", 5.2, 4.2, size=12, color=ACCENT, bold=True)

add_section_header(slide, "核心问题", 5.2, 4.9, PURPLE)
add_bullet_text(slide, "小卖家议价能力弱，履约成本高", 5.2, 5.3, size=12)
add_bullet_text(slide, "自动化程度低，制约整体效率", 5.2, 5.65, size=12)
add_bullet_text(slide, "规模效应缺失，物流成本居高不下", 5.2, 6.0, size=12)

add_source_note(slide, "sellers表关联order_items统计，按卖家销售额排序计算集中度与分层效率")

# =============================================================================
# 第8页：供应链核心指标
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "供应链核心指标", "07")

# 4个大KPI
add_kpi_card(slide, 0.5, 1.4, 2.1, 1.4, "12.56天", "平均配送时长", ACCENT)
add_kpi_card(slide, 2.8, 1.4, 2.1, 1.4, "97.02%", "配送完成率", TEAL)
add_kpi_card(slide, 5.1, 1.4, 2.1, 1.4, "91.89%", "准时配送率", PURPLE)
add_kpi_card(slide, 7.4, 1.4, 2.1, 1.4, "1.24%", "订单取消率", ACCENT_DARK)

# 履约拆解
add_section_header(slide, "履约全链路拆解", 0.6, 3.3, ACCENT)

# 三段可视化横条（总长度对应12.56天=100%）
total_days = 12.56
bar_total_width = 7.5

# 批准 10.28小时 = 0.43天
w1 = (0.43 / total_days) * bar_total_width
bar1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(3.8), Inches(w1), Inches(0.55))
bar1.fill.solid()
bar1.fill.fore_color.rgb = RGBColor(180, 200, 220)
bar1.line.fill.background()
tx = slide.shapes.add_textbox(Inches(0.6 + w1 + 0.1), Inches(3.88), Inches(3), Inches(0.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "订单批准  10.28h  占3.4%"
p.font.size = Pt(12)
p.font.color.rgb = GRAY

# 干线 2.8天
w2 = (2.8 / total_days) * bar_total_width
bar2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(4.6), Inches(w2), Inches(0.55))
bar2.fill.solid()
bar2.fill.fore_color.rgb = RGBColor(255, 180, 140)
bar2.line.fill.background()
tx = slide.shapes.add_textbox(Inches(0.6 + w2 + 0.1), Inches(4.68), Inches(3), Inches(0.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "干线运输  2.8天  占22.3%"
p.font.size = Pt(12)
p.font.color.rgb = GRAY

# 末端 9.33天
w3 = (9.33 / total_days) * bar_total_width
bar3 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.4), Inches(w3), Inches(0.55))
bar3.fill.solid()
bar3.fill.fore_color.rgb = ACCENT
bar3.line.fill.background()
tx = slide.shapes.add_textbox(Inches(0.6 + w3 + 0.1), Inches(5.48), Inches(3), Inches(0.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "末端配送  9.33天  占74.3%"
p.font.size = Pt(12)
p.font.bold = True
p.font.color.rgb = ACCENT

# 结论框
conclusion = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(6.25), Inches(8.8), Inches(0.5))
conclusion.fill.solid()
conclusion.fill.fore_color.rgb = ACCENT_LIGHT
conclusion.line.fill.background()
tx = slide.shapes.add_textbox(Inches(0.8), Inches(6.32), Inches(8.4), Inches(0.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "核心结论：末端配送占近3/4时长，是履约提速的关键突破口"
p.font.size = Pt(13)
p.font.bold = True
p.font.color.rgb = ACCENT_DARK

add_source_note(slide, "orders表三个时间节点差值计算：approved_at→delivered_carrier→delivered_customer")

# =============================================================================
# 第9页：配送分布与用户体验
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "配送分布与用户体验", "08")

# 分位数KPI横排
add_kpi_card(slide, 0.5, 1.4, 1.7, 1.25, "10.2天", "P50 中位数", TEAL)
add_kpi_card(slide, 2.35, 1.4, 1.7, 1.25, "15.1天", "P75", TEAL)
add_kpi_card(slide, 4.2, 1.4, 1.7, 1.25, "23.1天", "P90", PURPLE)
add_kpi_card(slide, 6.05, 1.4, 1.7, 1.25, "31.4天", "P95", ACCENT_DARK)
add_kpi_card(slide, 7.9, 1.4, 1.7, 1.25, "46.1天", "P99", ACCENT)

# 左：分布特征
add_section_header(slide, "分布特征：右偏 + 长尾拖尾", 0.6, 3.05, ACCENT)
add_bullet_text(slide, "6成订单集中在7-15天区间", 0.6, 3.45, size=12)
add_bullet_text(slide, "P99高达46.1天，长尾拖垮整体体验", 0.6, 3.8, size=12)
add_bullet_text(slide, "长尾慢单是差评和投诉的主要来源", 0.6, 4.15, size=12)

# 差评率进度条
add_section_header(slide, "配送时长 vs 差评率", 0.6, 4.75, TEAL)
add_progress_bar(slide, 0.6, 5.2, 3, 3.2, TEAL, "0-7天  3.2%")
add_progress_bar(slide, 0.6, 5.6, 3, 41.7, ACCENT, "30天+  41.7%")

# 右：满意度关联
add_section_header(slide, "时效与满意度强相关", 5.2, 3.05, PURPLE)
add_bullet_text(slide, "5分好评平均配送：10.7天", 5.2, 3.45, size=12)
add_bullet_text(slide, "1分差评平均配送：21.3天", 5.2, 3.8, size=12)
add_bullet_text(slide, "两者差距超一倍", 5.2, 4.15, size=12, color=ACCENT, bold=True)

# 对比框
cmp_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.2), Inches(4.8), Inches(4.2), Inches(1.3))
cmp_box.fill.solid()
cmp_box.fill.fore_color.rgb = LIGHT_GRAY
cmp_box.line.fill.background()

tx = slide.shapes.add_textbox(Inches(5.4), Inches(4.9), Inches(3.8), Inches(0.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "配送时长是用户满意度的第一决定因素"
p.font.size = Pt(12)
p.font.bold = True
p.font.color.rgb = DARK

p = tf.add_paragraph()
p.text = "每多等1天，差评率上升约3个百分点"
p.font.size = Pt(11)
p.font.color.rgb = GRAY

add_source_note(slide, "delivery_days字段分位数计算；关联order_reviews评分做交叉分析")

# =============================================================================
# 第10页：五大核心瓶颈
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "五大核心供应链瓶颈", "09")

bottlenecks = [
    ("01", "区域配送失衡", "南北差 11.84天", "北部基建薄弱，资源分配不均", ACCENT, ACCENT_LIGHT),
    ("02", "末端配送低效", "占总时长 74.3%", "网点密度不足 + 交通拥堵", TEAL, TEAL_LIGHT),
    ("03", "卖家高度分散", "中位数仅 6单", "无规模效应，议价能力弱", PURPLE, PURPLE_LIGHT),
    ("04", "物流成本偏高", "占售价 16.6%", "大件品类侵蚀利润严重", ACCENT_DARK, ACCENT_LIGHT),
    ("05", "订单取消率高", "取消率 1.24%", "等待时间过长是主要原因", GRAY, LIGHT_GRAY),
]

y = 1.45
for num, title, data, desc, color, bg in bottlenecks:
    # 序号圆
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.6), Inches(y+0.05), Inches(0.5), Inches(0.5))
    circle.fill.solid()
    circle.fill.fore_color.rgb = color
    circle.line.fill.background()
    tx = slide.shapes.add_textbox(Inches(0.6), Inches(y+0.1), Inches(0.5), Inches(0.4))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = num
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # 标题+数据卡片
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.3), Inches(y), Inches(2.8), Inches(0.65))
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.fill.background()
    
    tx = slide.shapes.add_textbox(Inches(1.45), Inches(y+0.05), Inches(2.5), Inches(0.3))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = color
    
    tx = slide.shapes.add_textbox(Inches(1.45), Inches(y+0.32), Inches(2.5), Inches(0.3))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = data
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DARK
    
    # 描述
    tx = slide.shapes.add_textbox(Inches(4.4), Inches(y+0.15), Inches(5), Inches(0.4))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = desc
    p.font.size = Pt(12.5)
    p.font.color.rgb = GRAY
    
    y += 1.0

add_source_note(slide, "基于空间/品类/卖家/物流多维度交叉分析识别，全部量化指标均可追溯至原始表")

# =============================================================================
# 第11页：需求预测模型
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "需求预测模型", "10")

add_kpi_card(slide, 0.5, 1.4, 2.8, 1.3, "56.1%", "随机森林 MAPE", ACCENT)
add_kpi_card(slide, 3.6, 1.4, 2.8, 1.3, "~120%", "ARMA基准 MAPE", TEAL)
add_kpi_card(slide, 6.7, 1.4, 2.8, 1.3, "53%", "精度提升幅度", PURPLE)

# 左：数据集划分 + 特征
add_section_header(slide, "数据集划分（严格时序切分）", 0.6, 3.1, ACCENT)
add_bullet_text(slide, "训练集：前742天（96.1%）", 0.6, 3.5, size=11.5)
add_bullet_text(slide, "测试集：最后30天（3.9%）", 0.6, 3.83, size=11.5)
add_bullet_text(slide, "按时间顺序切分，不随机打乱", 0.6, 4.16, size=11.5)
add_bullet_text(slide, "杜绝数据泄露风险", 0.6, 4.49, size=11.5, color=ACCENT, bold=True)

add_section_header(slide, "输入特征（共32个）", 0.6, 5.05, TEAL)
add_bullet_text(slide, "时间日历特征 10个", 0.6, 5.45, size=11)
add_bullet_text(slide, "滞后特征 6个（前1/2/3/7/14/30天）", 0.6, 5.75, size=11)
add_bullet_text(slide, "滚动统计 16个（4窗口×4统计量，全部shift(1)）", 0.6, 6.05, size=11)

# 右：模型对比 + 分区域
add_section_header(slide, "双模型对比", 5.2, 3.1, PURPLE)
add_bullet_text(slide, "ARMA：经典时序基准模型", 5.2, 3.5, size=11.5)
add_bullet_text(slide, "随机森林：集成机器学习算法", 5.2, 3.83, size=11.5)
add_bullet_text(slide, "网格搜索3折CV自动调参", 5.2, 4.16, size=11.5)
add_bullet_text(slide, "最优：max_depth=7, n_estimators=100", 5.2, 4.49, size=11.5)

add_section_header(slide, "分区域效果", 5.2, 5.05, ACCENT)
regions_mape = [
    ("东南部", 45.89, ACCENT),
    ("东北部", 63.08, TEAL),
    ("中西部", 68.94, PURPLE),
    ("南  部", 90.58, GRAY),
    ("北  部", 79.21, GRAY),
]
for i, (name, mape, color) in enumerate(regions_mape):
    y = 5.45 + i * 0.3
    tx = slide.shapes.add_textbox(Inches(5.2), Inches(y), Inches(1), Inches(0.25))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = name
    p.font.size = Pt(10.5)
    p.font.bold = True
    add_progress_bar(slide, 6.1, y+0.02, 2, 100 - mape/2, color, f"MAPE {mape}%")

add_source_note(slide, "demand_forecast_model.py实现，sklearn.RandomForest + statsmodels.ARMA")

# =============================================================================
# 第12页：优化方向建议
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "优化方向建议", "11")

directions = [
    ("物流网络优化", ACCENT, ACCENT_LIGHT, [
        "东南部增设前置分拣仓",
        "核心城市冲刺次日达",
        "北部集货+统仓共配",
        "末端网点加密压缩长尾",
    ]),
    ("库存精细化管理", TEAL, TEAL_LIGHT, [
        "TOP品类基于预测自动补货",
        "长尾品类提升安全库存",
        "建立缺货预警机制",
        "滞销品跨区调拨清仓",
    ]),
    ("卖家生态分级赋能", PURPLE, PURPLE_LIGHT, [
        "头部卖家绿色通道",
        "S/A/B/C分级差异化运营",
        "输出预测工具与SOP",
        "提升中小卖家履约能力",
    ]),
]

for i, (title, color, bg, items) in enumerate(directions):
    left = 0.5 + i * 3.15
    
    # 卡片背景
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(1.4), Inches(2.95), Inches(4.8))
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = MID_GRAY
    card.line.width = Pt(1)
    
    # 顶部标题条
    header = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(1.4), Inches(2.95), Inches(0.65))
    header.fill.solid()
    header.fill.fore_color.rgb = color
    header.line.fill.background()
    
    tx = slide.shapes.add_textbox(Inches(left), Inches(1.52), Inches(2.95), Inches(0.45))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # 列表
    for j, item in enumerate(items):
        y = 2.35 + j * 0.55
        # 圆点
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left+0.25), Inches(y+0.08), Inches(0.12), Inches(0.12))
        dot.fill.solid()
        dot.fill.fore_color.rgb = color
        dot.line.fill.background()
        
        tx = slide.shapes.add_textbox(Inches(left+0.5), Inches(y), Inches(2.3), Inches(0.4))
        tf = tx.text_frame
        p = tf.paragraphs[0]
        p.text = item
        p.font.size = Pt(12)
        p.font.color.rgb = DARK

# 底部说明
note = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(6.45), Inches(9), Inches(0.45))
note.fill.solid()
note.fill.fore_color.rgb = LIGHT_GRAY
note.line.fill.background()
tx = slide.shapes.add_textbox(Inches(0.7), Inches(6.52), Inches(8.6), Inches(0.35))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "注：以上为基于数据分析结论推导的业务方案，属项目产出内容，非Olist数据集原始信息"
p.font.size = Pt(10)
p.font.color.rgb = GRAY
p.font.italic = True

add_source_note(slide, "基于数据分析结论推导的业务建议，属项目产出方案，非Olist原始数据内容")

# =============================================================================
# 第13页：核心结论
# =============================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_title_bar(slide, "核心结论", "12")

conclusions = [
    ("订单高度集中于东南部，圣保罗一州占42%，区域分化严重", ACCENT),
    ("品类与卖家均呈头部集中特征，长尾分散拖累整体效率", TEAL),
    ("末端配送占74.3%时长，是供应链第一瓶颈，直接影响满意度", PURPLE),
    ("南北时效差11.84天，30天以上配送差评率超40%", ACCENT_DARK),
    ("随机森林预测MAPE 56.1%，较ARMA基准提升53%，可支撑补货", ACCENT),
    ("优化抓手：前置仓+智能补货+卖家分级，三维联动降本增效", TEAL),
]

y = 1.5
for i, (c, color) in enumerate(conclusions):
    # 序号方块
    sq = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(y), Inches(0.55), Inches(0.55))
    sq.fill.solid()
    sq.fill.fore_color.rgb = color
    sq.line.fill.background()
    
    tx = slide.shapes.add_textbox(Inches(0.6), Inches(y+0.07), Inches(0.55), Inches(0.4))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = str(i+1)
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # 结论文字
    tx2 = slide.shapes.add_textbox(Inches(1.35), Inches(y+0.08), Inches(8), Inches(0.5))
    tf2 = tx2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = c
    p2.font.size = Pt(14)
    p2.font.color.rgb = DARK
    
    y += 0.78

add_source_note(slide, "全部结论基于Olist真实数据集量化分析得出，Python代码可复现验证")

# 保存
prs.save('巴西电商供应链数据分析报告_美化版.pptx')
print(f"美化升级版PPT生成完成，共{len(prs.slides)}页")
