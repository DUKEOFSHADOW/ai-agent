#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分析Excel模板结构，特别是内部分工二维表
"""

import openpyxl
import os

def analyze_excel_structure():
    """分析Excel模板结构"""
    excel_path = "d:\\Desktop\\Agent\\销服交接.xlsx"
    
    if not os.path.exists(excel_path):
        print(f"文件不存在: {excel_path}")
        return
    
    print("=" * 80)
    print("分析Excel模板结构")
    print("=" * 80)
    
    # 打开Excel文件
    wb = openpyxl.load_workbook(excel_path)
    ws = wb.active
    
    print(f"工作表名称: {ws.title}")
    print(f"最大行数: {ws.max_row}")
    print(f"最大列数: {ws.max_column}")
    print()
    
    # 分析内部分工二维表
    print("内部分工二维表分析:")
    print("-" * 60)
    
    # 查找内部分工相关的区域
    for row in range(1, ws.max_row + 1):
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(row=row, column=col)
            if cell.value and "内部分工" in str(cell.value):
                print(f"找到'内部分工'区域: 第{row}行, 第{col}列")
                
                # 打印该区域的内容
                print("内部分工区域内容:")
                for r in range(row, row + 10):  # 查看10行
                    if r > ws.max_row:
                        break
                    row_content = []
                    for c in range(1, 6):  # 查看前5列
                        if c > ws.max_column:
                            break
                        cell_val = ws.cell(row=r, column=c).value
                        row_content.append(f"{cell_val or ''}")
                    print(f"第{r}行: {row_content}")
                print()
                
                # 查找包含'销售'、'PM'、'交付'等关键词的行
                print("内部分工角色分析:")
                for r in range(row + 1, row + 10):
                    if r > ws.max_row:
                        break
                    for c in range(1, 6):
                        if c > ws.max_column:
                            break
                        cell_val = ws.cell(row=r, column=c).value
                        if cell_val and any(keyword in str(cell_val) for keyword in ['销售', 'PM', '交付', '售前', '客户']):
                            print(f"角色: '{cell_val}' 在 第{r}行, 第{c}列")
    
    # 查找包含'客户'、'部门'等关键词的单元格
    print("\n客户和部门相关字段分析:")
    print("-" * 60)
    
    for row in range(1, ws.max_row + 1):
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(row=row, column=col)
            if cell.value:
                cell_text = str(cell.value)
                if any(keyword in cell_text for keyword in ['客户', '部门', '公司', '联系人']):
                    print(f"字段: '{cell_text}' 在 第{row}行, 第{col}列")
    
    wb.close()

if __name__ == '__main__':
    analyze_excel_structure()
