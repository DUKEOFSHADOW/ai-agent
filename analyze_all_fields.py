#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分析Excel模板的所有字段位置
"""

from openpyxl import load_workbook

def analyze_all_fields():
    template_path = "销服交接.xlsx"
    
    try:
        wb = load_workbook(template_path)
        ws = wb.active
        
        print("=" * 80)
        print("分析Excel模板的所有字段位置")
        print("=" * 80)
        
        # 查找包含'xx'或'XX'的单元格
        print("\n查找包含'xx'或'XX'的单元格（需要填写的位置）")
        print("=" * 80)
        
        xx_positions = []
        for row in range(1, ws.max_row + 1):
            for col in range(1, ws.max_column + 1):
                cell = ws.cell(row=row, column=col)
                if cell.value and isinstance(cell.value, str):
                    value_upper = cell.value.upper()
                    if 'XX' in value_upper or 'xx' in cell.value.lower():
                        xx_positions.append((row, col, cell.value))
                        print(f"第{row}行, 第{col}列: {cell.value}")
        
        print(f"\n共找到 {len(xx_positions)} 个需要填写的位置")
        
        # 查找左侧的字段名
        print("\n" + "=" * 80)
        print("查找左侧的字段名（用于标识）")
        print("=" * 80)
        
        for row, col, value in xx_positions:
            # 查找左侧的字段名
            field_name = None
            if col > 1:
                left_cell = ws.cell(row=row, column=col-1)
                if left_cell.value and isinstance(left_cell.value, str):
                    field_name = left_cell.value.strip()
            
            if field_name:
                print(f"第{row}行, 第{col}列 (填写位置) - 左侧字段: {field_name}")
            else:
                # 如果左侧没有，查找上方的字段名
                if row > 1:
                    above_cell = ws.cell(row=row-1, column=col)
                    if above_cell.value and isinstance(above_cell.value, str):
                        field_name = above_cell.value.strip()
                
                if field_name:
                    print(f"第{row}行, 第{col}列 (填写位置) - 上方字段: {field_name}")
                else:
                    print(f"第{row}行, 第{col}列 (填写位置) - 未找到字段名")
        
    except Exception as e:
        print(f"分析Excel模板时出错: {str(e)}")

if __name__ == "__main__":
    analyze_all_fields()
