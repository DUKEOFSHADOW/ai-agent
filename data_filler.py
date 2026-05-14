#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据填充模块，将提取的信息自动填入销服交接表
"""

import os
from openpyxl import load_workbook
from config import Config
from smart_matcher import SmartMatcher

class DataFiller:
    """数据填充模块，将提取的信息自动填入销服交接表"""
    
    def __init__(self, template_path=None):
        """
        初始化数据填充器
        :param template_path: 模板文件路径
        """
        self.template_path = template_path
        # 从配置文件中加载字段映射关系
        self.field_mapping = Config.DATA_FILLER['field_mapping']
        
        # 初始化智能匹配器
        self.smart_matcher = SmartMatcher()
        
        # 销服交接表的字段位置映射（根据实际表格结构）
        # 格式: '字段名': (行, 列)
        self.field_positions = {
            # 基本信息
            'company': (12, 3),              # 签约客户名称
            'industry': (12, 5),             # 所在行业（云学堂二级行业）
            'company_size': (14, 3),         # 企业人数规模（当年最新的准确企业人数）
            'business_status': (14, 5),      # 当年客户经营情况：增长/收缩/稳定
            'departments': (15, 3),          # 客户最大三个业务部门，及岗位名称
            'account_count': (15, 5),        # 购买账号数量
            'internal_network': (16, 3),     # 是否涉及内网环境
            'data_security': (16, 5),        # 数据安全和隐私：说明数据保护措施和隐私政策
            'risk_assessment': (17, 3),      # 风险评估：记录可能影响交付进度的风险因素及缓解措施
            'other_info': (17, 5),           # 其他情况补充
            
            # 内部分工字段（直接映射到二维表）
            'internal_sales_manager': (6, 5),     # 销售经理（新客销售）姓名
            'internal_pm': (7, 5),           # PM（CSM、技术咨询部）姓名
            'internal_delivery_manager': (8, 5),       # 交付经理（CSM）姓名
            'internal_pre_sales': (9, 5),       # 售前支持姓名
            'internal_account_manager': (10, 5),      # 客户经理（老客销售）姓名
            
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
            'extra_services': (31, 3),       # 订单外服务约定（例如赠送试题导入、平台时长、账号等）
            'additional_modules': (32, 3),   # 是否购买增购模块（例如智能教练、人才发展等）
            'payment_plan': (33, 3),         # 回款计划：是否关联客户的回款要求
            'trial_platform': (34, 3),       # 是否开通试用平台，试用平台是否产生数据
            'api_integration': (35, 3),      # 接口对接方式: （企微/钉钉/飞书/第三方系统接口服务）
            'standard_process': (36, 3),     # 云学堂标准项目管理过程及产出物是否适用
            
            # 交接资料
            'procurement_background': (38, 3),   # 项目采购背景：记录项目的采购背景和需求
            'requirement_clarification': (39, 3), # 项目需求澄清：明确平台定位、关键岗位和重点项目
            'pre_sales_docs': (40, 3),       # 售前方案及售前调研成果：交接售前方案文档和调研成果
            'bid_docs': (41, 3),             # 招投标三件套文件（招标文件，投标文件、投标方案）
            'communication_record': (42, 3), # 沟通记录: 记录交接前期和客户会议的详细沟通内容和共识
            'contact_details': (43, 3),      # 对接人姓名、微信名、职位及沟通风格
            'service_expectations': (44, 3), # 对客户成功经理的服务预期
            'tech_details': (45, 3),         # 技术对接细节: 列出技术对接的具体要求和标准
            'sow_document': (46, 3),         # SOW说明书（大项目必填）
            'onsite_delivery': (47, 3),      # 驻场交付的需求
            'annual_plan': (48, 3),          # 年度培训规划，重点项目
            
            # 协同目标
            'collaboration_goal': (51, 3),   # 协同目标
        }
        
        # 字段别名映射（用于模糊匹配）
        self.field_aliases = {
            'company': ['公司名称', '公司', '客户公司', '企业名称', '客户名称', '客户', '签约客户', '客户姓名'],
            'industry': ['行业', '所在行业', '二级行业', '云学堂二级行业'],
            'company_size': ['企业人数', '人数规模', '企业规模', '员工人数', '公司人数'],
            'business_status': ['经营情况', '客户经营情况', '经营状况'],
            'departments': ['业务部门', '部门', '业务部'],
            'account_count': ['账号数量', '购买账号', '账号数', '账户数量'],
            'internal_network': ['内网', '内网环境', '是否内网'],
            'data_security': ['数据安全', '隐私', '数据保护', '安全措施'],
            'risk_assessment': ['风险', '风险评估', '风险因素'],
            'other_info': ['其他', '补充', '其他情况', '备注'],
            'internal_sales_manager': ['销售经理', '新客销售', '销售', '销售负责人', '销售主管'],
            'internal_pm': ['PM', '项目经理', '项目管理', '项目负责人'],
            'internal_delivery_manager': ['交付经理', 'CSM', '客户成功', '客户成功经理'],
            'internal_pre_sales': ['售前支持', '售前', '售前顾问', '技术支持'],
            'internal_account_manager': ['客户经理', '老客销售', '客户关系', '客户专员'],
            'expected_launch': ['上线时间', '预期上线', '项目时间', '交付时间'],
            'extra_services': ['额外服务', '赠送', '服务约定', '订单外服务'],
            'additional_modules': ['增购', '模块', '增购模块', '扩展模块'],
            'payment_plan': ['回款', '回款计划', '付款', '收款'],
            'trial_platform': ['试用', '试用平台', '测试平台'],
            'api_integration': ['接口', '对接', 'API', '系统集成'],
            'standard_process': ['标准流程', '项目管理', '标准过程'],
            'procurement_background': ['采购背景', '项目背景', '背景'],
            'requirement_clarification': ['需求澄清', '需求明确', '需求确认'],
            'pre_sales_docs': ['售前方案', '调研成果', '售前文档'],
            'bid_docs': ['招投标', '投标', '招标文件', '投标文件'],
            'communication_record': ['沟通记录', '会议纪要', '沟通内容', '交流记录'],
            'contact_details': ['对接人', '联系人', '负责人'],
            'service_expectations': ['服务预期', '客户预期', '服务要求'],
            'tech_details': ['技术细节', '技术要求', '技术对接'],
            'sow_document': ['SOW', '说明书', '工作说明书'],
            'onsite_delivery': ['驻场', '现场交付', '驻场需求'],
            'annual_plan': ['年度计划', '培训规划', '年度规划'],
            'collaboration_goal': ['协同目标', '合作目标', '共同目标'],
        }
    
    def create_template(self, output_path):
        """
        创建销服交接表模板
        :param output_path: 输出路径
        """
        # 直接复制原模板文件
        if self.template_path and os.path.exists(self.template_path):
            import shutil
            shutil.copy2(self.template_path, output_path)
            print(f"模板已创建: {output_path}")
        else:
            raise Exception("模板文件不存在")
    
    def find_xx_positions(self, ws):
        """
        查找表格中所有包含'xx'或'XX'的单元格位置
        :param ws: 工作表对象
        :return: 字典，键为字段名，值为(行, 列)元组
        """
        xx_positions = {}
        
        for row in range(1, ws.max_row + 1):
            for col in range(1, ws.max_column + 1):
                cell = ws.cell(row=row, column=col)
                if cell.value and isinstance(cell.value, str):
                    value_upper = cell.value.upper()
                    if 'XX' in value_upper or 'xx' in cell.value.lower():
                        # 查找左侧或上方的字段名
                        field_name = None
                        
                        # 优先查找左侧的字段名
                        if col > 1:
                            left_cell = ws.cell(row=row, column=col-1)
                            if left_cell.value and isinstance(left_cell.value, str):
                                field_name = left_cell.value.strip()
                        
                        # 如果左侧没有，查找上方的字段名
                        if not field_name and row > 1:
                            above_cell = ws.cell(row=row-1, column=col)
                            if above_cell.value and isinstance(above_cell.value, str):
                                field_name = above_cell.value.strip()
                        
                        if field_name:
                            xx_positions[field_name] = (row, col)
        
        return xx_positions
    
    def fuzzy_match_field(self, extracted_field, extracted_value=None, context=None):
        """
        模糊匹配字段名 - 使用智能匹配器
        :param extracted_field: 提取的字段名
        :param extracted_value: 提取的字段值（可选，用于辅助匹配）
        :param context: 上下文信息（可选，用于区分客户/自己公司）
        :return: 匹配的标准字段名，如果没有匹配则返回None
        """
        # 首先使用智能匹配器
        matched = self.smart_matcher.match_field(extracted_field, extracted_value, context)
        if matched:
            return matched
        
        # 如果智能匹配器没有匹配到，使用传统的匹配方法
        extracted_field_lower = extracted_field.lower()
        
        # 直接匹配
        if extracted_field in self.field_positions:
            return extracted_field
        
        # 别名匹配
        for standard_field, aliases in self.field_aliases.items():
            for alias in aliases:
                if alias in extracted_field or extracted_field in alias:
                    return standard_field
        
        # 包含匹配
        for standard_field in self.field_positions.keys():
            if standard_field in extracted_field_lower:
                return standard_field
            if extracted_field_lower in standard_field:
                return standard_field
        
        return None
    
    def fill_data(self, info, output_path):
        """
        将提取的信息填充到表格中
        :param info: 提取的信息字典
        :param output_path: 输出路径
        """
        # 必须使用原模板文件
        if not self.template_path or not os.path.exists(self.template_path):
            raise Exception("模板文件不存在")
        
        # 复制原模板文件
        import shutil
        shutil.copy2(self.template_path, output_path)
        
        # 加载复制的模板
        wb = load_workbook(output_path)
        ws = wb.active
        
        # 查找所有xx位置
        xx_positions = self.find_xx_positions(ws)
        
        # 填充数据到对应位置
        filled_fields = []
        unfilled_fields = []
        
        # 辅助函数：判断是否是人名
        def is_person_name(name):
            name_str = str(name)
            # 常见姓氏
            surnames = {'张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '高'}
            # 常见头衔
            titles = ['先生', '女士', '总', '经理', '主管', '负责人', '老师', '总监', '专员', '助理']
            
            # 检查是否包含姓氏
            if len(name_str) >= 2 and name_str[0] in surnames:
                return True
            # 检查是否包含头衔
            if any(title in name_str for title in titles):
                return True
            return False
        
        # 辅助函数：判断是否是部门名称
        def is_department_name(name):
            name_str = str(name)
            # 常见部门关键词
            dept_keywords = ['部', '部门', '中心', '团队', '处', '科', '室', '组', '厅', '局', '司']
            # 常见部门名称
            common_depts = ['销售部', '市场部', '人力资源部', 'HR部', '技术部', '研发部', '产品部', '运营部', '财务部', '行政部']
            
            # 检查是否包含部门关键词
            if any(keyword in name_str for keyword in dept_keywords):
                return True
            # 检查是否是常见部门名称
            if name_str in common_depts:
                return True
            return False
        
        for field, value in info.items():
            if value and str(value).strip():  # 只处理非空值
                # 检查是否是内部分工相关信息（直接字段映射）
                internal_role_matched = False
                
                # 优先检查内部分工字段的别名
                internal_fields = ['internal_sales_manager', 'internal_pm', 'internal_delivery_manager', 'internal_pre_sales', 'internal_account_manager']
                matched_internal_field = None
                
                # 检查是否匹配内部分工字段的别名
                for internal_field in internal_fields:
                    if internal_field in self.field_aliases:
                        aliases = self.field_aliases[internal_field]
                        field_lower = field.lower()
                        if field_lower == internal_field or any(alias.lower() in field_lower or field_lower in alias.lower() for alias in aliases):
                            matched_internal_field = internal_field
                            break
                
                # 如果匹配到内部分工字段
                if matched_internal_field and matched_internal_field in self.field_positions:
                    position = self.field_positions[matched_internal_field]
                    if position:
                        try:
                            # 检查是否是合并单元格
                            cell = ws.cell(row=position[0], column=position[1])
                            if cell.coordinate not in ws.merged_cells:
                                # 不是合并单元格，直接设置值
                                ws.cell(row=position[0], column=position[1], value=value)
                                filled_fields.append((field, matched_internal_field, value))
                            else:
                                # 是合并单元格，找到合并区域的第一个单元格
                                for merged_cell in ws.merged_cells:
                                    if cell.coordinate in merged_cell:
                                        # 找到合并区域的左上角单元格
                                        min_col, min_row, max_col, max_row = merged_cell.min_col, merged_cell.min_row, merged_cell.max_col, merged_cell.max_row
                                        # 先取消合并
                                        ws.unmerge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                        # 设置值
                                        ws.cell(row=min_row, column=min_col, value=value)
                                        # 重新合并（如果需要）
                                        ws.merge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                        filled_fields.append((field, matched_internal_field, value))
                                        break
                            internal_role_matched = True
                        except Exception as e:
                            print(f"填充内部分工 {matched_internal_field} 时出错: {str(e)}")
                            unfilled_fields.append((field, value))
                
                # 检查是否是内部分工字段的精确匹配
                elif field in self.field_positions:
                    # 检查是否是内部分工字段
                    if field in internal_fields:
                        # 直接获取位置并填充
                        position = self.field_positions[field]
                        if position:
                            try:
                                # 检查是否是合并单元格
                                cell = ws.cell(row=position[0], column=position[1])
                                if cell.coordinate not in ws.merged_cells:
                                    # 不是合并单元格，直接设置值
                                    ws.cell(row=position[0], column=position[1], value=value)
                                    filled_fields.append((field, field, value))
                                else:
                                    # 是合并单元格，找到合并区域的第一个单元格
                                    for merged_cell in ws.merged_cells:
                                        if cell.coordinate in merged_cell:
                                            # 找到合并区域的左上角单元格
                                            min_col, min_row, max_col, max_row = merged_cell.min_col, merged_cell.min_row, merged_cell.max_col, merged_cell.max_row
                                            # 先取消合并
                                            ws.unmerge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                            # 设置值
                                            ws.cell(row=min_row, column=min_col, value=value)
                                            # 重新合并（如果需要）
                                            ws.merge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                            filled_fields.append((field, field, value))
                                            break
                                internal_role_matched = True
                            except Exception as e:
                                print(f"填充内部分工 {field} 时出错: {str(e)}")
                                unfilled_fields.append((field, value))
                
                # 如果不是内部分工信息，尝试普通字段匹配
                if not internal_role_matched:
                    # 推断上下文信息
                    context = None
                    field_lower = field.lower()
                    value_lower = str(value).lower()
                    
                    # 检查是否是客户相关信息
                    if any(keyword in field_lower or keyword in value_lower for keyword in ['客户', '甲方', '乙方', '客户公司', '委托方']):
                        context = '客户'
                    # 检查是否是内部相关信息
                    elif any(keyword in field_lower or keyword in value_lower for keyword in ['内部', '我们', '我方', '公司']):
                        context = '内部'
                    
                    # 尝试模糊匹配字段（传入字段名、值和上下文，提高匹配准确度）
                    matched_field = self.fuzzy_match_field(field, value, context)
                    
                    if matched_field and matched_field in self.field_positions and not isinstance(self.field_positions[matched_field], dict):
                        row, col = self.field_positions[matched_field]
                        try:
                            # 检查是否是合并单元格
                            cell = ws.cell(row=row, column=col)
                            if cell.coordinate not in ws.merged_cells:
                                # 不是合并单元格，直接设置值
                                ws.cell(row=row, column=col, value=value)
                                filled_fields.append((field, matched_field, value))
                            else:
                                # 是合并单元格，找到合并区域的第一个单元格
                                for merged_cell in ws.merged_cells:
                                    if cell.coordinate in merged_cell:
                                        # 找到合并区域的左上角单元格
                                        min_col, min_row, max_col, max_row = merged_cell.min_col, merged_cell.min_row, merged_cell.max_col, merged_cell.max_row
                                        # 先取消合并
                                        ws.unmerge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                        # 设置值
                                        ws.cell(row=min_row, column=min_col, value=value)
                                        # 重新合并（如果需要）
                                        ws.merge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                        filled_fields.append((field, matched_field, value))
                                        break
                        except Exception as e:
                            print(f"填充字段 {field} 到位置 ({row}, {col}) 时出错: {str(e)}")
                            unfilled_fields.append((field, value))
                
                # 检查是否直接匹配到xx位置
                if not internal_role_matched and field in xx_positions:
                    # 如果字段名直接匹配到xx位置
                    row, col = xx_positions[field]
                    try:
                        # 检查是否是合并单元格
                        cell = ws.cell(row=row, column=col)
                        if cell.coordinate not in ws.merged_cells:
                            # 不是合并单元格，直接设置值
                            ws.cell(row=row, column=col, value=value)
                            filled_fields.append((field, field, value))
                        else:
                            # 是合并单元格，找到合并区域的第一个单元格
                            for merged_cell in ws.merged_cells:
                                if cell.coordinate in merged_cell:
                                    # 找到合并区域的左上角单元格
                                    min_col, min_row, max_col, max_row = merged_cell.min_col, merged_cell.min_row, merged_cell.max_col, merged_cell.max_row
                                    # 先取消合并
                                    ws.unmerge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                    # 设置值
                                    ws.cell(row=min_row, column=min_col, value=value)
                                    # 重新合并（如果需要）
                                    ws.merge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                    filled_fields.append((field, field, value))
                                    break
                    except Exception as e:
                        print(f"填充字段 {field} 到位置 ({row}, {col}) 时出错: {str(e)}")
                        unfilled_fields.append((field, value))
                
                # 尝试更宽松的模糊匹配
                if not internal_role_matched:
                    matched = False
                    for standard_field, aliases in self.field_aliases.items():
                        # 检查字段名是否包含在别名中，或别名是否包含字段名
                        field_lower = field.lower()
                        if any(field_lower in alias.lower() or alias.lower() in field_lower for alias in aliases):
                            if standard_field in self.field_positions and not isinstance(self.field_positions[standard_field], dict):
                                row, col = self.field_positions[standard_field]
                                try:
                                    # 检查是否是合并单元格
                                    cell = ws.cell(row=row, column=col)
                                    if cell.coordinate not in ws.merged_cells:
                                        # 不是合并单元格，直接设置值
                                        ws.cell(row=row, column=col, value=value)
                                        filled_fields.append((field, standard_field, value))
                                    else:
                                        # 是合并单元格，找到合并区域的第一个单元格
                                        for merged_cell in ws.merged_cells:
                                            if cell.coordinate in merged_cell:
                                                # 找到合并区域的左上角单元格
                                                min_col, min_row, max_col, max_row = merged_cell.min_col, merged_cell.min_row, merged_cell.max_col, merged_cell.max_row
                                                # 先取消合并
                                                ws.unmerge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                                # 设置值
                                                ws.cell(row=min_row, column=min_col, value=value)
                                                # 重新合并（如果需要）
                                                ws.merge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
                                                filled_fields.append((field, standard_field, value))
                                                break
                                except Exception as e:
                                    print(f"填充字段 {field} 到位置 ({row}, {col}) 时出错: {str(e)}")
                                    unfilled_fields.append((field, value))
                                matched = True
                                break
                    if not matched:
                        unfilled_fields.append((field, value))
        
        # 保存文件
        wb.save(output_path)
        
        print(f"数据已填充到: {output_path}")
        print(f"成功填充 {len(filled_fields)} 个字段")
        if filled_fields:
            print("已填充的字段:")
            for original, matched, value in filled_fields:
                print(f"  - {original} -> {matched}: {value}")
        
        if unfilled_fields:
            print(f"\n未填充的字段 ({len(unfilled_fields)} 个):")
            for field, value in unfilled_fields:
                print(f"  - {field}: {value}")
        
        return output_path
    
    def get_all_field_names(self):
        """
        获取所有字段名称（用于前端显示）
        使用智能匹配器中的字段定义
        :return: 字段名称列表
        """
        return self.smart_matcher.get_all_field_names()
