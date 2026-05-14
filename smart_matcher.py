#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智能字段匹配模块
使用多种算法进行字段名和内容的智能匹配
"""

import re
from difflib import SequenceMatcher

class SmartMatcher:
    """智能匹配器，用于匹配提取的字段和表格字段"""
    
    def __init__(self):
        """初始化智能匹配器"""
        # 定义所有表格字段及其详细描述
        self.table_fields = {
            # 基本信息
            'client_name': {
                'name': '客户名称',
                'keywords': ['客户', '客户名称', '客户单位', '甲方', '乙方', '客户公司', '委托方'],
                'patterns': [r'客户[:：]\s*([^\n]+)', r'([^\n]{2,20})(?:公司|集团|企业)'],
                'context': ['基本信息', '客户信息']
            },
            'company': {
                'name': '签约客户名称',
                'keywords': ['签约', '签约客户', '合同', '合作方', '客户名称'],
                'patterns': [r'签约[:：]\s*([^\n]+)', r'合同[:：]\s*([^\n]+)'],
                'context': ['基本信息', '签约信息']
            },
            'industry': {
                'name': '所在行业（云学堂二级行业）',
                'keywords': ['行业', '领域', 'sector', 'industry', '所属行业', '业务领域'],
                'patterns': [r'行业[:：]\s*([^\n]+)', r'(互联网|科技|金融|教育|医疗|制造|零售|房地产|汽车|能源|物流)'],
                'context': ['基本信息', '行业信息']
            },
            'company_size': {
                'name': '企业人数规模（当年最新的准确企业人数）',
                'keywords': ['人数', '规模', '员工', '人员', '企业人数', '公司人数', '团队规模', '员工数量'],
                'patterns': [r'(\d+)\s*人', r'人数[:：]\s*(\d+)', r'规模[:：]\s*(\d+)'],
                'context': ['基本信息', '规模信息']
            },
            'business_status': {
                'name': '当年客户经营情况：增长/收缩/稳定',
                'keywords': ['经营', '业绩', '发展', '增长', '收缩', '稳定', '经营状况', '业务发展'],
                'patterns': [r'经营[:：]\s*([^\n]+)', r'(增长|上升|扩张|收缩|下降|稳定|平稳)'],
                'context': ['基本信息', '经营状况']
            },
            'departments': {
                'name': '客户最大三个业务部门，及岗位名称',
                'keywords': ['部门', '业务部', '事业部', '岗位', '职位', '业务部门', '核心部门'],
                'patterns': [r'部门[:：]\s*([^\n]+)', r'([^，。\n]{2,10})部'],
                'context': ['基本信息', '组织架构']
            },
            'account_count': {
                'name': '购买账号数量',
                'keywords': ['账号', '账户', 'license', '许可', '用户数', '账号数', '购买数量'],
                'patterns': [r'(\d+)\s*个?账号', r'(\d+)\s*个?用户', r'账号[:：]\s*(\d+)'],
                'context': ['基本信息', '账号信息']
            },
            'internal_network': {
                'name': '是否涉及内网环境',
                'keywords': ['内网', '局域网', '私有', '本地部署', '内部网络', '内网环境'],
                'patterns': [r'内网[:：]\s*(是|否|有|无)', r'(内网|局域网|私有部署|本地部署)'],
                'context': ['基本信息', '技术环境']
            },
            'data_security': {
                'name': '数据安全和隐私：说明数据保护措施和隐私政策',
                'keywords': ['数据安全', '安全', '隐私', '保护', '数据保护', '信息安全', '保密'],
                'patterns': [r'安全[:：]\s*([^\n]+)', r'隐私[:：]\s*([^\n]+)'],
                'context': ['基本信息', '安全要求']
            },
            'risk_assessment': {
                'name': '风险评估：记录可能影响交付进度的风险因素及缓解措施',
                'keywords': ['风险', '风险评估', '风险因素', '缓解措施', '风险点', '潜在风险'],
                'patterns': [r'风险[:：]\s*([^\n]+)'],
                'context': ['基本信息', '风险管理']
            },
            'other_info': {
                'name': '其他情况补充',
                'keywords': ['其他', '补充', '备注', '说明', '其他情况', '其他信息', '补充说明'],
                'patterns': [r'其他[:：]\s*([^\n]+)', r'备注[:：]\s*([^\n]+)'],
                'context': ['基本信息', '补充信息']
            },
            
            # 联系人信息
            'contact_university': {
                'name': '企业大学/学院',
                'keywords': ['企业大学', '企业学院', '培训中心', '企业培训', '大学', '学院'],
                'patterns': [r'企业大学[:：]\s*([^\n]+)', r'学院[:：]\s*([^\n]+)'],
                'context': ['联系人', '企业大学']
            },
            'contact_hr': {
                'name': 'HR部（含培训部）',
                'keywords': ['HR', '人力资源', '人事', 'HR部门', '人力部', '人事部'],
                'patterns': [r'HR[:：]\s*([^\n]+)', r'人力资源[:：]\s*([^\n]+)', r'人事[:：]\s*([^\n]+)'],
                'context': ['联系人', 'HR']
            },
            'contact_business': {
                'name': '业务部门',
                'keywords': ['业务', '业务部', '业务部门', '业务线', '业务单元'],
                'patterns': [r'业务[:：]\s*([^\n]+)'],
                'context': ['联系人', '业务部门']
            },
            'contact_training': {
                'name': '业务培训部',
                'keywords': ['培训部', '培训', '学习发展', 'LD', '培训部门'],
                'patterns': [r'培训[:：]\s*([^\n]+)'],
                'context': ['联系人', '培训部门']
            },
            'contact_td_od': {
                'name': 'TD/OD部门',
                'keywords': ['TD', 'OD', '人才发展', '组织发展', 'Talent', 'Organization', '人才'],
                'patterns': [r'TD[:：]\s*([^\n]+)', r'OD[:：]\s*([^\n]+)', r'人才[:：]\s*([^\n]+)'],
                'context': ['联系人', '人才发展']
            },
            'contact_it': {
                'name': 'IT部门/信息化部门',
                'keywords': ['IT', '信息化', '技术部', '系统部', '数字化', 'IT部门', '信息部'],
                'patterns': [r'IT[:：]\s*([^\n]+)', r'信息化[:：]\s*([^\n]+)', r'技术[:：]\s*([^\n]+)'],
                'context': ['联系人', 'IT部门']
            },
            'contact_admin': {
                'name': 'admin账号管理者（必填）',
                'keywords': ['admin', '管理员', '账号管理', '系统管理员', '超级管理员', '系统管理'],
                'patterns': [r'admin[:：]\s*([^\n]+)', r'管理员[:：]\s*([^\n]+)'],
                'context': ['联系人', '管理员']
            },
            
            # 项目信息
            'expected_launch': {
                'name': '预期上线时间',
                'keywords': ['上线', '上线时间', '交付时间', '实施时间', '启动时间', '项目时间', '计划时间'],
                'patterns': [r'上线[:：]\s*([^\n]+)', r'(\d{4}[年/-]\d{1,2}[月/-]\d{1,2})'],
                'context': ['项目信息', '时间计划']
            },
            'extra_services': {
                'name': '订单外服务约定（例如赠送试题导入、平台时长、账号等）',
                'keywords': ['订单外', '赠送', '额外服务', '增值服务', '附加服务', '免费服务', '赠送服务'],
                'patterns': [r'赠送[:：]\s*([^\n]+)', r'额外[:：]\s*([^\n]+)'],
                'context': ['项目信息', '服务约定']
            },
            'additional_modules': {
                'name': '是否购买增购模块（例如智能教练、人才发展等）',
                'keywords': ['增购', '模块', '智能教练', '人才发展', '额外模块', '功能模块', '扩展模块'],
                'patterns': [r'增购[:：]\s*([^\n]+)', r'模块[:：]\s*([^\n]+)'],
                'context': ['项目信息', '模块购买']
            },
            'payment_plan': {
                'name': '回款计划：是否关联客户的回款要求',
                'keywords': ['回款', '付款', '支付', '回款计划', '付款方式', '账期', '收款', '付款计划'],
                'patterns': [r'回款[:：]\s*([^\n]+)', r'付款[:：]\s*([^\n]+)'],
                'context': ['项目信息', '财务']
            },
            'trial_platform': {
                'name': '是否开通试用平台，试用平台是否产生数据',
                'keywords': ['试用', '测试', '试用平台', 'POC', '试点', '测试环境'],
                'patterns': [r'试用[:：]\s*([^\n]+)', r'测试[:：]\s*([^\n]+)'],
                'context': ['项目信息', '试用']
            },
            'api_integration': {
                'name': '接口对接方式: （企微/钉钉/飞书/第三方系统接口服务）详细说明各种接口对接方式的要求',
                'keywords': ['接口', 'API', '对接', '集成', '企微', '钉钉', '飞书', '第三方', '系统对接'],
                'patterns': [r'接口[:：]\s*([^\n]+)', r'API[:：]\s*([^\n]+)', r'(企微|钉钉|飞书|微信|OA|ERP|HR系统)'],
                'context': ['项目信息', '技术对接']
            },
            'standard_process': {
                'name': '云学堂标准项目管理过程及产出物是否适用',
                'keywords': ['标准流程', '项目管理', '产出物', '标准过程', '实施流程', '标准管理'],
                'patterns': [r'流程[:：]\s*([^\n]+)', r'(适用|不适用)'],
                'context': ['项目信息', '流程']
            },
            
            # 交接资料
            'procurement_background': {
                'name': '项目采购背景：记录项目的采购背景和需求',
                'keywords': ['采购背景', '项目背景', '背景', '立项', '采购原因', '项目来源'],
                'patterns': [r'背景[:：]\s*([^\n]+)', r'采购[:：]\s*([^\n]+)'],
                'context': ['交接资料', '背景']
            },
            'requirement_clarification': {
                'name': '项目需求澄清：明确平台定位、关键岗位和重点项目',
                'keywords': ['需求澄清', '平台定位', '关键岗位', '重点项目', '需求确认', '需求明确'],
                'patterns': [r'需求[:：]\s*([^\n]+)', r'澄清[:：]\s*([^\n]+)'],
                'context': ['交接资料', '需求']
            },
            'pre_sales_docs': {
                'name': '售前方案及售前调研成果：交接售前方案文档和调研成果',
                'keywords': ['售前方案', '调研成果', '方案', '售前', '调研报告', '售前文档'],
                'patterns': [r'方案[:：]\s*([^\n]+)', r'售前[:：]\s*([^\n]+)', r'调研[:：]\s*([^\n]+)'],
                'context': ['交接资料', '售前']
            },
            'bid_docs': {
                'name': '招投标三件套文件（招标文件，投标文件、投标方案）',
                'keywords': ['招投标', '招标文件', '投标文件', '投标方案', '标书', '招标', '投标'],
                'patterns': [r'招标[:：]\s*([^\n]+)', r'投标[:：]\s*([^\n]+)', r'标书[:：]\s*([^\n]+)'],
                'context': ['交接资料', '招投标']
            },
            'communication_record': {
                'name': '沟通记录: 记录交接前期和客户会议的详细沟通内容和共识',
                'keywords': ['沟通记录', '会议纪要', '会议记录', '沟通内容', '共识', '沟通'],
                'patterns': [r'沟通[:：]\s*([^\n]+)', r'会议[:：]\s*([^\n]+)'],
                'context': ['交接资料', '沟通']
            },
            'contact_details': {
                'name': '对接人姓名、微信名、职位及沟通风格',
                'keywords': ['对接人', '联系人', '微信', '职位', '联系方式', '对接', '负责人'],
                'patterns': [r'对接人[:：]\s*([^\n]+)', r'联系人[:：]\s*([^\n]+)', r'负责人[:：]\s*([^\n]+)'],
                'context': ['交接资料', '对接人']
            },
            'service_expectations': {
                'name': '对客户成功经理的服务预期',
                'keywords': ['服务预期', '客户预期', '服务要求', '成功经理', 'CSM', '服务标准'],
                'patterns': [r'预期[:：]\s*([^\n]+)', r'要求[:：]\s*([^\n]+)'],
                'context': ['交接资料', '服务']
            },
            'tech_details': {
                'name': '技术对接细节: 列出技术对接的具体要求和标准',
                'keywords': ['技术细节', '技术要求', '技术对接', '技术方案', '技术', '技术标准'],
                'patterns': [r'技术[:：]\s*([^\n]+)', r'细节[:：]\s*([^\n]+)'],
                'context': ['交接资料', '技术']
            },
            'sow_document': {
                'name': 'SOW说明书（大项目必填）',
                'keywords': ['SOW', '工作说明书', '说明书', 'Statement of Work', '工作范围'],
                'patterns': [r'SOW[:：]\s*([^\n]+)', r'说明书[:：]\s*([^\n]+)'],
                'context': ['交接资料', 'SOW']
            },
            'onsite_delivery': {
                'name': '驻场交付的需求',
                'keywords': ['驻场', '现场交付', '驻场需求', '现场支持', '现场', '现场服务'],
                'patterns': [r'驻场[:：]\s*([^\n]+)', r'现场[:：]\s*([^\n]+)'],
                'context': ['交接资料', '驻场']
            },
            'annual_plan': {
                'name': '年度培训规划，重点项目',
                'keywords': ['年度计划', '年度规划', '培训规划', '重点项目', '年度', '培训计划'],
                'patterns': [r'年度[:：]\s*([^\n]+)', r'规划[:：]\s*([^\n]+)', r'计划[:：]\s*([^\n]+)'],
                'context': ['交接资料', '年度计划']
            },
            
            # 协同目标
            'collaboration_goal': {
                'name': '协同目标',
                'keywords': ['协同目标', '合作目标', '共同目标', '目标', 'KPI', '指标', '合作'],
                'patterns': [r'目标[:：]\s*([^\n]+)', r'协同[:：]\s*([^\n]+)'],
                'context': ['协同目标', '目标']
            }
        }
    
    def calculate_similarity(self, str1, str2):
        """
        计算两个字符串的相似度
        使用多种算法综合计算
        """
        if not str1 or not str2:
            return 0.0
        
        str1 = str(str1).lower().strip()
        str2 = str(str2).lower().strip()
        
        # 1. 完全匹配
        if str1 == str2:
            return 1.0
        
        # 2. 包含匹配
        if str1 in str2 or str2 in str1:
            return 0.9
        
        # 3. 编辑距离相似度
        seq_sim = SequenceMatcher(None, str1, str2).ratio()
        
        # 4. 关键词匹配
        keywords_sim = self._keyword_similarity(str1, str2)
        
        # 综合相似度
        return max(seq_sim, keywords_sim)
    
    def _keyword_similarity(self, str1, str2):
        """基于关键词的相似度计算"""
        # 提取关键词（去除常见停用词）
        stop_words = {'的', '了', '和', '是', '在', '有', '我', '都', '个', '与', '也', '对', '为', '能', '很', '可以', '就', '不', '会', '要', '没有', '我们', '这', '上', '他', '而', '及', '与', '或', '但', '等'}
        
        words1 = set([w for w in str1 if w not in stop_words and len(w) > 1])
        words2 = set([w for w in str2 if w not in stop_words and len(w) > 1])
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union) if union else 0.0
    
    def match_field(self, extracted_field_name, extracted_value=None, context=None):
        """
        匹配提取的字段到表格字段
        :param extracted_field_name: 提取的字段名
        :param extracted_value: 提取的字段值（可选，用于辅助匹配）
        :param context: 上下文信息（可选，用于区分客户/自己公司）
        :return: 匹配的表格字段名，如果没有匹配则返回None
        """
        best_match = None
        best_score = 0.0
        
        # 预处理：区分部门和人名
        is_person = False
        is_department = False
        
        if extracted_value:
            value_str = str(extracted_value)
            
            # 检查是否是部门名称
            dept_keywords = ['部', '部门', '中心', '团队', '处', '科', '室', '组', '厅', '局', '司']
            common_depts = ['销售部', '市场部', '人力资源部', 'HR部', '技术部', '研发部', '产品部', '运营部', '财务部', '行政部']
            
            if any(dept_keyword in value_str for dept_keyword in dept_keywords) or value_str in common_depts:
                is_department = True
            
            # 检查是否是人名
            # 常见中文姓氏（扩展）
            surnames = {'张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '高', '郑', '梁', '谢', '宋', '唐', '许', '韩', '冯', '邓', '曹', '彭', '曾', '肖', '田', '董', '袁', '潘', '于', '蒋', '蔡', '余', '杜', '叶', '程', '苏', '魏', '吕', '丁', '任', '沈', '姚', '卢', '姜', '崔', '钟', '谭', '陆', '汪', '范', '金', '石', '廖', '贾', '夏', '韦', '付', '方', '白', '邹', '孟', '熊', '秦', '邱', '江', '尹', '薛', '闫', '段', '雷', '侯', '龙', '史', '陶', '黎', '贺', '顾', '毛', '郝', '龚', '邵', '万', '钱', '严', '覃', '武', '戴', '莫', '孔', '向', '汤'}
            # 常见头衔
            titles = ['先生', '女士', '总', '经理', '主管', '负责人', '老师', '总监', '专员', '助理', '工程师', '顾问', '代表', '经理', '主任', '部长', '科长', '处长', '院长', '校长', '局长']
            
            # 检查是否是人名格式
            if len(value_str) >= 2 and len(value_str) <= 6:
                # 检查第一个字是否是常见姓氏
                if value_str[0] in surnames:
                    is_person = True
                # 检查是否包含职位称呼
                if any(title in value_str for title in titles):
                    is_person = True
            
            # 检查字段名是否暗示是联系人或部门
            if extracted_field_name:
                field_lower = extracted_field_name.lower()
                # 联系人相关关键词
                contact_keywords = ['联系人', '销售', '负责', '经理', '总', '先生', '女士', '对接人', '负责人', '客户', '业务']
                if any(keyword in field_lower for keyword in contact_keywords):
                    is_person = True
                # 部门相关关键词
                dept_field_keywords = ['部门', '部', '中心', '团队', '组织', '机构']
                if any(keyword in field_lower for keyword in dept_field_keywords):
                    is_department = True
            
            # 特别处理："销售：刘璐"这样的格式
            if ':' in value_str or '：' in value_str:
                parts = re.split('[：:]', value_str)
                if len(parts) == 2:
                    name_part = parts[1].strip()
                    # 检查第二部分是否是人名
                    if len(name_part) >= 2 and len(name_part) <= 6:
                        if name_part[0] in surnames or any(title in name_part for title in titles):
                            is_person = True
                            is_department = False
        
        for table_field, config in self.table_fields.items():
            score = 0.0
            
            # 1. 完全匹配优先
            if extracted_field_name == table_field:
                # 字段名完全匹配，直接返回
                return table_field
            
            # 2. 与字段名匹配
            name_sim = self.calculate_similarity(extracted_field_name, config['name'])
            score = max(score, name_sim)
            
            # 3. 与关键词匹配
            for keyword in config['keywords']:
                keyword_sim = self.calculate_similarity(extracted_field_name, keyword)
                score = max(score, keyword_sim)
            
            # 3. 如果提供了值，尝试与模式匹配
            if extracted_value and config['patterns']:
                for pattern in config['patterns']:
                    try:
                        if re.search(pattern, str(extracted_value), re.IGNORECASE):
                            score = max(score, 0.8)
                            break
                    except:
                        pass
            
            # 4. 上下文匹配
            if context:
                # 区分客户公司和自己公司
                if '客户' in config['context'] and '客户' in context:
                    score += 0.15
                if '内部' in context and '内部' in config['context']:
                    score += 0.15
            
            # 5. 部门与人名区分
            if table_field == 'departments':
                if is_person:
                    # 如果是部门字段但值是人名，降低分数
                    score -= 0.4
                elif is_department:
                    # 如果是部门字段且值是部门名称，增加分数
                    score += 0.4
                # 如果字段名包含部门相关关键词，增加分数
                if extracted_field_name and any(keyword in extracted_field_name for keyword in ['部门', '部', '中心', '团队']):
                    score += 0.3
            
            # 6. 联系人字段匹配
            if any(field in table_field for field in ['contact_', 'admin']):
                if is_person:
                    # 如果是联系人字段且值是人名，增加分数
                    score += 0.2
                elif not is_person:
                    # 如果是联系人字段但值不是人名，降低分数
                    score -= 0.4
            
            # 7. 特殊字段处理
            if table_field == 'requirement_clarification':
                # 项目需求字段
                if '需求' in extracted_field_name or '项目' in extracted_field_name or '开发' in extracted_field_name:
                    score += 0.4
                # 如果值包含需求相关内容，增加分数
                if extracted_value and any(keyword in str(extracted_value) for keyword in ['需求', '开发', '项目', '功能', '系统', '网站', '平台', '官网', '企业']):
                    score += 0.4
                # 确保项目需求字段的分数高于客户名称字段
                score += 0.2
            
            if table_field == 'payment_plan':
                # 预算字段
                if '预算' in extracted_field_name or '金额' in extracted_field_name or '万' in str(extracted_value):
                    score += 0.3
            
            # 8. 公司名称字段
            if table_field in ['client_name', 'company']:
                if '公司' in extracted_field_name or '客户' in extracted_field_name or '企业' in extracted_field_name or '集团' in extracted_field_name:
                    score += 0.3
                # 避免将联系人匹配到公司名称字段
                if is_person:
                    score -= 0.6
                # 增强公司名称匹配
                if extracted_value:
                    value_str = str(extracted_value)
                    if any(keyword in value_str for keyword in ['公司', '企业', '集团', '有限公司', '有限责任公司', '股份有限公司']):
                        score += 0.4
            
            # 9. 联系人字段特殊处理
            if table_field == 'contact_details':
                if '联系人' in extracted_field_name or '客户' in extracted_field_name or '销售' in extracted_field_name:
                    score += 0.4
                if is_person:
                    score += 0.4
            
            if table_field == 'contact_business':
                if '业务' in extracted_field_name or '部门' in extracted_field_name:
                    score += 0.4
                if is_department:
                    score += 0.3
                # 避免将人名匹配到业务部门字段
                if is_person:
                    score -= 0.5
            
            # 10. 避免错误匹配
            if table_field == 'internal_network':
                # 避免将内部销售匹配到内网字段
                if '销售' in extracted_field_name or is_person:
                    score -= 0.5
            
            # 更新最佳匹配
            if score > best_score and score >= 0.5:  # 阈值0.5
                best_score = score
                best_match = table_field
        
        # 如果没有匹配到，尝试基于值类型进行匹配
        if not best_match:
            if is_person:
                # 尝试匹配到联系人字段
                for field in ['contact_details', 'contact_hr', 'contact_business']:
                    if field in self.table_fields:
                        best_match = field
                        break
            elif is_department:
                # 尝试匹配到部门字段
                best_match = 'departments'
        
        return best_match
    
    def get_all_field_names(self):
        """获取所有表格字段的显示名称"""
        return {field: config['name'] for field, config in self.table_fields.items()}
    
    def get_field_keywords(self, field_name):
        """获取字段的关键词列表"""
        if field_name in self.table_fields:
            return self.table_fields[field_name]['keywords']
        return []


# 全局匹配器实例
matcher = SmartMatcher()

if __name__ == '__main__':
    # 测试
    test_cases = [
        ('客户', '北京科技有限公司'),
        ('公司', '北京科技有限公司'),
        ('行业', '互联网'),
        ('人数', '500'),
        ('经营', '增长'),
        ('部门', '销售部'),
        ('账号', '100'),
        ('内网', '否'),
        ('安全', '高'),
        ('HR', '人力资源部'),
        ('上线时间', '2024-06'),
        ('回款', '30天'),
        ('接口', '企微'),
        ('对接人', '张三'),
    ]
    
    print("智能匹配测试：")
    print("-" * 80)
    for field, value in test_cases:
        matched = matcher.match_field(field, value)
        if matched:
            field_name = matcher.table_fields[matched]['name']
            print(f"'{field}' -> '{matched}' ({field_name})")
        else:
            print(f"'{field}' -> 未匹配")
