from openpyxl import load_workbook

# 读取Excel文件
file_path = 'd:\\Desktop\\Agent\\销服交接.xlsx'
try:
    # 加载工作簿
    wb = load_workbook(file_path)
    print("工作表名称:", wb.sheetnames)
    
    # 选择第一个工作表
    ws = wb.active
    print(f"当前活动工作表: {ws.title}")
    
    # 获取表头
    header = []
    for row in ws.iter_rows(min_row=1, max_row=1, values_only=True):
        header = list(row)
    print("\n表头信息:")
    for i, col in enumerate(header):
        print(f"列{i+1}: {col}")
    
    # 获取前5行数据
    print("\n前5行数据:")
    for i, row in enumerate(ws.iter_rows(min_row=1, max_row=6, values_only=True)):
        if i == 0:
            continue
        print(f"行{i}: {row}")
    
    # 获取工作表维度
    print(f"\n工作表维度: {ws.max_row}行 x {ws.max_column}列")
    
except Exception as e:
    print(f"读取Excel文件时出错: {e}")
