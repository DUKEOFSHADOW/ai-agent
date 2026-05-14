#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证Excel模板结构和字段位置映射
"""

import os
from openpyxl import load_workbook

# 模板路径
template_path = 'd:\\Desktop\\Agent\\销服交接.xlsx'

if not os.path.exists(template_path):
    print(f"模板文件不存在: {template_path}")
    exit(1)

print("=" * 80)
print("验证Excel模板结构")
print("=" * 80)

# 加载模板
wb = load_workbook(template_path)
ws = wb.active

print(f"工作表名称: {ws.title}")
print(f"工作表尺寸: {ws.max_row} 行 x {ws.max_column} 列")

# 查找包含'xx'的单元格（需要填充的位置）
print("\n查找包含'xx'的单元格:")
print("-" * 80)
xx_cells = []

for row in range(1, ws.max_row + 1):
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)
        if cell.value and isinstance(cell.value, str) and 'xx' in cell.value.lower():
            xx_cells.append((row, col, cell.value))
            # 查找左侧的字段名
            field_name = None
            if col > 1:
                left_cell = ws.cell(row=row, column=col-1)
                if left_cell.value and isinstance(left_cell.value, str):
                    field_name = left_cell.value.strip()
            
            # 如果左侧没有，查找上方的字段名
            if not field_name and row > 1:
                above_cell = ws.cell(row=row-1, column=col)
                if above_cell.value and isinstance(above_cell.value, str):
                    field_name = above_cell.value.strip()
            
            print(f"单元格 [{row}, {col}] = {repr(cell.value)} -> 字段: {field_name or '未知'}")

print(f"\n共找到 {len(xx_cells)} 个需要填充的单元格")

# 验证当前的字段位置映射
print("\n" + "=" * 80)
print("验证当前字段位置映射")
print("=" * 80)

current_mapping = {
    # 基本信息
    'client_name': (3, 2),           # 客户名称
    'company': (3, 4),               # 客户名称（签约客户名称）
    'industry': (12, 5),             # 所在行业（云学堂二级行业）
    'company_size': (14, 3),         # 企业人数规模
    'business_status': (14, 5),      # 当年客户经营情况
    'departments': (15, 3),          # 客户最大三个业务部门，及岗位名称
    'account_count': (15, 5),        # 购买账号数量
    'internal_network': (16, 3),     # 是否涉及内网环境
    'data_security': (16, 5),        # 数据安全和隐私
    'risk_assessment': (17, 3),      # 风险评估
    'other_info': (17, 5),           # 其他情况补充
    
    # 联系人信息
    'contact_university': (21, 3),   # 企业大学/学院
    'contact_hr': (22, 3),           # HR部（含培训部）
    'contact_business': (23, 3),     # 业务部门
    'contact_training': (24, 3),     # 业务培训部
    'contact_td_od': (25, 3),        # TD/OD部门
    'contact_it': (26, 3),           # IT部门/信息化部门
    'contact_admin': (27, 3),        # admin账号管理者（必填）
    
    # 项目信息
    'expected_launch': (30, 3),      # 预期上线时间
    'extra_services': (31, 3),       # 订单外服务约定
    'additional_modules': (32, 3),   # 是否购买增购模块
    'payment_plan': (33, 3),         # 回款计划
    'trial_platform': (34, 3),       # 是否开通试用平台
    'api_integration': (35, 3),      # 接口对接方式
    'standard_process': (36, 3),     # 云学堂标准项目管理过程及产出物是否适用
    
    # 交接资料
    'procurement_background': (38, 3),   # 项目采购背景
    'requirement_clarification': (39, 3), # 项目需求澄清
    'pre_sales_docs': (40, 3),       # 售前方案及售前调研成果
    'bid_docs': (41, 3),             # 招投标三件套文件
    'communication_record': (42, 3), # 沟通记录
    'contact_details': (43, 3),      # 对接人姓名、微信名、职位及沟通风格
    'service_expectations': (44, 3), # 对客户成功经理的服务预期
    'tech_details': (45, 3),         # 技术对接细节
    'sow_document': (46, 3),         # SOW说明书（大项目必填）
    'onsite_delivery': (47, 3),      # 驻场交付的需求
    'annual_plan': (48, 3),          # 年度培训规划，重点项目
    
    # 协同目标
    'collaboration_goal': (51, 2),   # 协同目标
}

print("\n验证字段位置是否包含'xx':")
print("-" * 80)

for field, (row, col) in current_mapping.items():
    cell = ws.cell(row=row, column=col)
    cell_value = cell.value
    has_xx = False
    if cell_value and isinstance(cell_value, str) and 'xx' in cell_value.lower():
        has_xx = True
    
    # 查找字段名
    field_name = None
    if col > 1:
        left_cell = ws.cell(row=row, column=col-1)
        if left_cell.value and isinstance(left_cell.value, str):
            field_name = left_cell.value.strip()
    
    if not field_name and row > 1:
        above_cell = ws.cell(row=row-1, column=col)
        if above_cell.value and isinstance(above_cell.value, str):
            field_name = above_cell.value.strip()
    
    status = "✓" if has_xx else "✗"
    print(f"{status} {field}: [{row}, {col}] -> 字段: {field_name or '未知'} -> 值: {repr(cell_value)}")

print("\n" + "=" * 80)
print("验证完成")
print("=" * 80)
