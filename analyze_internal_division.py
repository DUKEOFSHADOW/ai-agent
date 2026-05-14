#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
详细分析Excel模板的内部分工部分
"""

from openpyxl import load_workbook

def analyze_internal_division():
    template_path = "销服交接.xlsx"
    
    try:
        wb = load_workbook(template_path)
        ws = wb.active
        
        print("=" * 80)
        print("内部分工部分详细分析")
        print("=" * 80)
        
        # 分析第6-10行（内部分工部分）
        for row in range(6, 11):
            print(f"\n第{row}行:")
            for col in range(1, 11):
                cell = ws.cell(row=row, column=col)
                if cell.value:
                    print(f"  第{col}列: {cell.value}")
        
        print("\n" + "=" * 80)
        print("查找包含'xx'或'XX'的单元格（内部分工部分）")
        print("=" * 80)
        
        for row in range(6, 11):
            for col in range(1, 11):
                cell = ws.cell(row=row, column=col)
                if cell.value and isinstance(cell.value, str):
                    value_upper = cell.value.upper()
                    if 'XX' in value_upper or 'xx' in cell.value.lower():
                        print(f"第{row}行, 第{col}列: {cell.value}")
        
        print("\n" + "=" * 80)
        print("查找左侧的字段名（内部分工部分）")
        print("=" * 80)
        
        for row in range(6, 11):
            for col in range(1, 4):
                cell = ws.cell(row=row, column=col)
                if cell.value and isinstance(cell.value, str):
                    print(f"第{row}行, 第{col}列: {cell.value}")
        
    except Exception as e:
        print(f"分析Excel模板时出错: {str(e)}")

if __name__ == "__main__":
    analyze_internal_division()
