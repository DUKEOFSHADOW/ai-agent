#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分析Excel模板结构，特别是内部分工二维表
"""

import os
import sys
from openpyxl import load_workbook

def analyze_excel(template_path):
    """
    分析Excel模板结构
    :param template_path: Excel模板路径
    """
    if not os.path.exists(template_path):
        print(f"文件不存在: {template_path}")
        return
    
    print(f"分析Excel模板: {template_path}")
    print("=" * 80)
    
    # 加载工作簿
    wb = load_workbook(template_path)
    ws = wb.active
    
    # 获取工作表的最大行和列
    max_row = ws.max_row
    max_col = ws.max_column
    
    print(f"工作表大小: {max_row}行 x {max_col}列")
    print("\n检查前50行的内容:")
    print("-" * 80)
    
    # 检查前50行的内容
    for row in range(1, min(max_row + 1, 50)):
        # 检查该行是否有内容
        has_content = False
        row_content = []
        
        for col in range(1, min(max_col + 1, 10)):  # 只检查前10列
            cell = ws.cell(row=row, column=col)
            value = cell.value
            if value:
                has_content = True
                row_content.append(f"{col}: {value}")
        
        if has_content:
            print(f"行 {row}: {', '.join(row_content)}")
    
    # 检查是否有内部分工相关的内容
    print("\n搜索内部分工相关内容:")
    print("-" * 80)
    
    for row in range(1, max_row + 1):
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            value = cell.value
            if value and "分工" in str(value):
                print(f"找到内部分工相关内容: 行 {row}, 列 {col}: {value}")
                # 打印周围的内容
                print("周围内容:")
                for r in range(max(1, row-5), min(max_row+1, row+10)):
                    row_content = []
                    for c in range(max(1, col-2), min(max_col+1, col+5)):
                        cell_val = ws.cell(row=r, column=c).value
                        if cell_val:
                            row_content.append(f"{c}: {cell_val}")
                    if row_content:
                        print(f"  行 {r}: {', '.join(row_content)}")
                print()
    
    wb.close()

def main():
    """
    主函数
    """
    template_path = "d:\\Desktop\\Agent\\销服交接.xlsx"
    analyze_excel(template_path)

if __name__ == '__main__':
    main()
