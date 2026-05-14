import re
from config import Config

class InfoExtractor:
    """信息提取模块，从文本中提取关键信息"""
    
    def __init__(self):
        """初始化信息提取器"""
        # 从配置文件中加载正则表达式模式
        self.patterns = Config.INFO_EXTRACTOR['patterns']
        self.industries = Config.INFO_EXTRACTOR['industries']
        
        # 定义表格中的所有字段及其关键词映射
        self.field_keywords = {
            # 基本信息
            'client_name': {
                'keywords': ['客户', '签约客户', '客户姓名', '客户单位', '甲方', '乙方', '委托方', '合作方'],
                'patterns': [
                    r'客户[:：]\s*([^\n]+)',
                    r'签约客户[:：]\s*([^\n]+)',
                    r'甲方[:：]\s*([^\n]+)',
                    r'乙方[:：]\s*([^\n]+)',
                    r'委托方[:：]\s*([^\n]+)',
                    r'合作方[:：]\s*([^\n]+)',
                ]
            },
            'company': {
                'keywords': ['签约客户名称', '公司', '企业', '单位', '客户公司', '签约方', '合同方', '合作方'],
                'patterns': [
                    r'签约[:：]\s*([^\n]+)',
                    r'签约客户[:：]\s*([^\n]+)',
                    r'客户名称[:：]\s*([^\n]+)',
                    r'合同[:：]\s*([^\n]+)',
                    r'合作[:：]\s*([^\n]+)',
                ]
            },
            'industry': {
                'keywords': ['行业', '所在行业', '二级行业', '云学堂二级行业', '领域', ' sector', ' industry'],
                'patterns': [
                    r'行业[:：]\s*([^\n]+)',
                    r'所属行业[:：]\s*([^\n]+)',
                    r'(互联网|科技|金融|教育|医疗|制造|零售|服务|房地产|汽车|能源|物流|电商|游戏|软件)',
                ]
            },
            'company_size': {
                'keywords': ['人数', '规模', '企业人数', '人员规模', '员工', '人数规模', '企业规模'],
                'patterns': [
                    r'(\d+)\s*人',
                    r'人数[:：]\s*(\d+)',
                    r'规模[:：]\s*(\d+)',
                    r'(\d+)\s*员工',
                    r'(\d+)\s*左右',
                    r'(\d+)\s*个',
                ]
            },
            'business_status': {
                'keywords': ['经营情况', '经营状况', '增长', '收缩', '稳定', '发展', '业绩'],
                'patterns': [
                    r'经营[:：]\s*([^\n]+)',
                    r'(增长|上升|扩张|发展良好|业绩上升)',
                    r'(收缩|下降|缩减|业绩下滑|裁员)',
                    r'(稳定|平稳|维持|持平)',
                ]
            },
            'departments': {
                'keywords': ['部门', '业务部门', '岗位', '职位', '部门名称', '业务部', '事业部'],
                'patterns': [
                    r'部门[:：]\s*([^\n]+)',
                    r'([^，。\n]{2,10})部',
                    r'([^，。\n]{2,15})部门',
                    r'([^，。\n]{2,10})中心',
                    r'([^，。\n]{2,10})团队',
                    r'岗位[:：]\s*([^\n]+)',
                ]
            },
            'account_count': {
                'keywords': ['账号', '购买账号', '账号数量', '用户数', 'license', '许可'],
                'patterns': [
                    r'(\d+)\s*个?账号',
                    r'(\d+)\s*个?用户',
                    r'账号[:：]\s*(\d+)',
                    r'购买[:：]\s*(\d+)',
                    r'(\d+)\s*license',
                ]
            },
            'internal_network': {
                'keywords': ['内网', '网络环境', '局域网', '内网环境', '私有部署'],
                'patterns': [
                    r'(是|否).*?内网',
                    r'内网[:：]\s*(是|否|有|无)',
                    r'网络[:：]\s*([^\n]+)',
                    r'(内网|局域网|私有部署|本地部署)',
                ]
            },
            'data_security': {
                'keywords': ['数据安全', '隐私', '安全', '数据保护', '保密'],
                'patterns': [
                    r'数据安全[:：]\s*([^\n]+)',
                    r'安全[:：]\s*([^\n]+)',
                    r'隐私[:：]\s*([^\n]+)',
                    r'(高|中|低).*?安全',
                ]
            },
            'risk_assessment': {
                'keywords': ['风险', '风险评估', '风险因素', '缓解措施', '风险点'],
                'patterns': [
                    r'风险[:：]\s*([^\n]+)',
                    r'风险评估[:：]\s*([^\n]+)',
                ]
            },
            'other_info': {
                'keywords': ['补充', '其他', '备注', '说明', '其他情况', '其他信息'],
                'patterns': [
                    r'补充[:：]\s*([^\n]+)',
                    r'备注[:：]\s*([^\n]+)',
                    r'其他[:：]\s*([^\n]+)',
                ]
            },
            # 联系人信息
            'contact_university': {
                'keywords': ['企业大学', '学院', '企业学院', '培训中心', '企业培训'],
                'patterns': [
                    r'企业大学[:：]\s*([^\n]+)',
                    r'学院[:：]\s*([^\n]+)',
                ]
            },
            'contact_hr': {
                'keywords': ['HR', '人力资源', '人事', '培训部', 'HR部门'],
                'patterns': [
                    r'HR[:：]\s*([^\n]+)',
                    r'人事[:：]\s*([^\n]+)',
                    r'人力资源[:：]\s*([^\n]+)',
                ]
            },
            'contact_business': {
                'keywords': ['业务部门', '业务部', '销售', '市场', '运营', '业务联系人', '业务对接人'],
                'patterns': [
                    r'业务[:：]\s*([^\n]+)',
                    r'销售[:：]\s*([^\n]+)',
                    r'市场[:：]\s*([^\n]+)',
                    r'运营[:：]\s*([^\n]+)',
                    r'业务联系人[:：]\s*([^\n]+)',
                    r'业务对接人[:：]\s*([^\n]+)',
                ]
            },
            'contact_training': {
                'keywords': ['培训部', '培训', '学习发展', 'LD'],
                'patterns': [
                    r'培训[:：]\s*([^\n]+)',
                    r'培训部[:：]\s*([^\n]+)',
                ]
            },
            'contact_td_od': {
                'keywords': ['TD', 'OD', '人才发展', '组织发展', 'Talent', 'Organization'],
                'patterns': [
                    r'TD[:：]\s*([^\n]+)',
                    r'OD[:：]\s*([^\n]+)',
                    r'人才发展[:：]\s*([^\n]+)',
                ]
            },
            'contact_it': {
                'keywords': ['IT', '信息化', '技术部', '系统部', '数字化'],
                'patterns': [
                    r'IT[:：]\s*([^\n]+)',
                    r'信息化[:：]\s*([^\n]+)',
                    r'技术[:：]\s*([^\n]+)',
                ]
            },
            'contact_admin': {
                'keywords': ['admin', '管理员', '账号管理', '系统管理员', '超级管理员'],
                'patterns': [
                    r'admin[:：]\s*([^\n]+)',
                    r'管理员[:：]\s*([^\n]+)',
                    r'账号管理[:：]\s*([^\n]+)',
                ]
            },
            # 项目信息
            'expected_launch': {
                'keywords': ['上线', '预期上线', '上线时间', '交付时间', '实施时间', '启动时间'],
                'patterns': [
                    r'上线[:：]\s*([^\n]+)',
                    r'时间[:：]\s*([^\n]+)',
                    r'(\d{4}[年/-]\d{1,2}[月/-]\d{1,2}[日]?|\d{1,2}[月/-]\d{1,2}[日]?)',
                ]
            },
            'extra_services': {
                'keywords': ['订单外', '赠送', '额外服务', '增值服务', '附加服务', '免费'],
                'patterns': [
                    r'赠送[:：]\s*([^\n]+)',
                    r'额外[:：]\s*([^\n]+)',
                    r'服务[:：]\s*([^\n]+)',
                ]
            },
            'additional_modules': {
                'keywords': ['增购', '模块', '智能教练', '人才发展', '额外模块', '功能模块'],
                'patterns': [
                    r'增购[:：]\s*([^\n]+)',
                    r'模块[:：]\s*([^\n]+)',
                    r'(智能教练|人才发展|考试|直播|微课)',
                ]
            },
            'payment_plan': {
                'keywords': ['回款', '付款', '支付', '回款计划', '付款方式', '账期'],
                'patterns': [
                    r'回款[:：]\s*([^\n]+)',
                    r'付款[:：]\s*([^\n]+)',
                    r'支付[:：]\s*([^\n]+)',
                ]
            },
            'trial_platform': {
                'keywords': ['试用', '测试', '试用平台', 'POC', '试点'],
                'patterns': [
                    r'试用[:：]\s*([^\n]+)',
                    r'测试[:：]\s*([^\n]+)',
                    r'(已开通|未开通).*?试用',
                ]
            },
            'api_integration': {
                'keywords': ['接口', 'API', '对接', '集成', '企微', '钉钉', '飞书', '第三方'],
                'patterns': [
                    r'接口[:：]\s*([^\n]+)',
                    r'API[:：]\s*([^\n]+)',
                    r'(企微|钉钉|飞书|微信|OA|ERP|HR系统)',
                    r'对接[:：]\s*([^\n]+)',
                ]
            },
            'standard_process': {
                'keywords': ['标准流程', '项目管理', '产出物', '标准过程', '实施流程'],
                'patterns': [
                    r'流程[:：]\s*([^\n]+)',
                    r'标准[:：]\s*([^\n]+)',
                    r'(适用|不适用)',
                ]
            },
            # 交接资料
            'procurement_background': {
                'keywords': ['采购背景', '项目背景', '背景', '立项', '采购原因'],
                'patterns': [
                    r'背景[:：]\s*([^\n]+)',
                    r'采购[:：]\s*([^\n]+)',
                ]
            },
            'requirement_clarification': {
                'keywords': ['需求澄清', '平台定位', '关键岗位', '重点项目', '需求确认'],
                'patterns': [
                    r'需求[:：]\s*([^\n]+)',
                    r'澄清[:：]\s*([^\n]+)',
                    r'定位[:：]\s*([^\n]+)',
                ]
            },
            'pre_sales_docs': {
                'keywords': ['售前方案', '调研成果', '方案', '售前', '调研报告'],
                'patterns': [
                    r'方案[:：]\s*([^\n]+)',
                    r'售前[:：]\s*([^\n]+)',
                    r'调研[:：]\s*([^\n]+)',
                ]
            },
            'bid_docs': {
                'keywords': ['招投标', '招标文件', '投标文件', '投标方案', '标书', '招标'],
                'patterns': [
                    r'招标[:：]\s*([^\n]+)',
                    r'投标[:：]\s*([^\n]+)',
                    r'标书[:：]\s*([^\n]+)',
                ]
            },
            'communication_record': {
                'keywords': ['沟通记录', '会议纪要', '会议记录', '沟通内容', '共识'],
                'patterns': [
                    r'沟通[:：]\s*([^\n]+)',
                    r'会议[:：]\s*([^\n]+)',
                    r'记录[:：]\s*([^\n]+)',
                ]
            },
            'contact_details': {
                'keywords': ['对接人', '联系人', '微信', '职位', '联系方式', '对接'],
                'patterns': [
                    r'对接人[:：]\s*([^\n]+)',
                    r'联系人[:：]\s*([^\n]+)',
                    r'负责人[:：]\s*([^\n]+)',
                ]
            },
            'service_expectations': {
                'keywords': ['服务预期', '客户预期', '服务要求', '成功经理', 'CSM'],
                'patterns': [
                    r'预期[:：]\s*([^\n]+)',
                    r'要求[:：]\s*([^\n]+)',
                    r'服务[:：]\s*([^\n]+)',
                ]
            },
            'tech_details': {
                'keywords': ['技术细节', '技术要求', '技术对接', '技术方案', '技术'],
                'patterns': [
                    r'技术[:：]\s*([^\n]+)',
                    r'细节[:：]\s*([^\n]+)',
                ]
            },
            'sow_document': {
                'keywords': ['SOW', '工作说明书', '说明书', 'Statement of Work'],
                'patterns': [
                    r'SOW[:：]\s*([^\n]+)',
                    r'说明书[:：]\s*([^\n]+)',
                ]
            },
            'onsite_delivery': {
                'keywords': ['驻场', '现场交付', '驻场需求', '现场支持', '现场'],
                'patterns': [
                    r'驻场[:：]\s*([^\n]+)',
                    r'现场[:：]\s*([^\n]+)',
                    r'(需要|不需要).*?驻场',
                ]
            },
            'annual_plan': {
                'keywords': ['年度计划', '年度规划', '培训规划', '重点项目', '年度'],
                'patterns': [
                    r'年度[:：]\s*([^\n]+)',
                    r'规划[:：]\s*([^\n]+)',
                    r'计划[:：]\s*([^\n]+)',
                ]
            },
            # 协同目标
            'collaboration_goal': {
                'keywords': ['协同目标', '合作目标', '共同目标', '目标', 'KPI', '指标'],
                'patterns': [
                    r'目标[:：]\s*([^\n]+)',
                    r'协同[:：]\s*([^\n]+)',
                    r'合作[:：]\s*([^\n]+)',
                ]
            },
            # 内部分工
            'internal_sales_manager': {
                'keywords': ['销售经理', '新客销售', '销售', '销售负责人', '销售主管'],
                'patterns': [
                    r'销售经理[:：]\s*([^\n]+)',
                    r'销售[:：]\s*([^\n]+)',
                    r'新客销售[:：]\s*([^\n]+)',
                ]
            },
            'internal_pm': {
                'keywords': ['PM', '项目经理', '项目管理', '项目负责人'],
                'patterns': [
                    r'PM[:：]\s*([^\n]+)',
                    r'项目经理[:：]\s*([^\n]+)',
                    r'项目管理[:：]\s*([^\n]+)',
                ]
            },
            'internal_delivery_manager': {
                'keywords': ['交付经理', 'CSM', '客户成功', '客户成功经理'],
                'patterns': [
                    r'交付经理[:：]\s*([^\n]+)',
                    r'CSM[:：]\s*([^\n]+)',
                    r'客户成功[:：]\s*([^\n]+)',
                ]
            },
            'internal_pre_sales': {
                'keywords': ['售前支持', '售前', '售前顾问', '技术支持'],
                'patterns': [
                    r'售前支持[:：]\s*([^\n]+)',
                    r'售前[:：]\s*([^\n]+)',
                    r'技术支持[:：]\s*([^\n]+)',
                ]
            },
            'internal_account_manager': {
                'keywords': ['客户经理', '老客销售', '客户关系', '客户专员'],
                'patterns': [
                    r'客户经理[:：]\s*([^\n]+)',
                    r'客户关系[:：]\s*([^\n]+)',
                    r'老客销售[:：]\s*([^\n]+)',
                ]
            }
        }
    
    def extract_all_fields(self, text):
        """
        从文本中提取所有可能的字段信息
        :param text: 输入文本
        :return: 提取的信息字典
        """
        # 首先提取所有可能的匹配，计算匹配度
        all_matches = []
        
        # 遍历所有字段定义
        for field_name, field_config in self.field_keywords.items():
            # 尝试所有模式
            for pattern in field_config['patterns']:
                try:
                    matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
                    if matches:
                        # 取第一个匹配结果
                        match = matches[0]
                        # 处理捕获组的情况
                        if isinstance(match, tuple):
                            match = ' '.join([m for m in match if m]).strip()
                        else:
                            match = match.strip()
                        
                        # 只保存非空且长度合理的匹配
                        if match and len(match) > 0 and len(match) < 500:
                            # 计算匹配度
                            similarity = self._calculate_similarity(field_name, match)
                            all_matches.append({
                                'field_name': field_name,
                                'value': match,
                                'similarity': similarity,
                                'pattern': pattern
                            })
                except Exception as e:
                    print(f"Pattern error for {field_name}: {e}")
                    continue
        
        # 按匹配度排序，优先处理匹配度高的
        all_matches.sort(key=lambda x: x['similarity'], reverse=True)
        
        # 去重，确保每个值只被使用一次
        used_values = set()
        extracted_info = {}
        
        for match_info in all_matches:
            field_name = match_info['field_name']
            value = match_info['value']
            
            # 检查值是否已经被使用
            if value not in used_values:
                # 特殊处理：区分部门和人名
                if field_name == 'departments':
                    # 检查是否是部门名称（包含'部'、'部门'等关键词）
                    dept_keywords = ['部', '部门', '中心', '团队', '处', '科', '室', '组', '厅', '局', '司']
                    common_depts = ['销售部', '市场部', '人力资源部', 'HR部', '技术部', '研发部', '产品部', '运营部', '财务部', '行政部']
                    
                    if any(dept_keyword in value for dept_keyword in dept_keywords) or value in common_depts:
                        # 检查是否包含"销售：刘璐"这样的格式
                        if ':' in value or '：' in value:
                            parts = re.split('[：:]', value)
                            if len(parts) == 2:
                                # 检查第二部分是否是人名
                                name_part = parts[1].strip()
                                surnames = {'张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '高'}
                                if len(name_part) >= 2 and name_part[0] in surnames:
                                    # 这是人名，跳过部门字段
                                    continue
                        extracted_info[field_name] = value
                        used_values.add(value)
                elif any(field_name.startswith(prefix) for prefix in ['contact_', 'admin']):
                    # 检查是否是人名（更完善的规则）
                    # 常见中文姓氏（扩展）
                    surnames = {'张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '高', '郑', '梁', '谢', '宋', '唐', '许', '韩', '冯', '邓', '曹', '彭', '曾', '肖', '田', '董', '袁', '潘', '于', '蒋', '蔡', '余', '杜', '叶', '程', '苏', '魏', '吕', '丁', '任', '沈', '姚', '卢', '姜', '崔', '钟', '谭', '陆', '汪', '范', '金', '石', '廖', '贾', '夏', '韦', '付', '方', '白', '邹', '孟', '熊', '秦', '邱', '江', '尹', '薛', '闫', '段', '雷', '侯', '龙', '史', '陶', '黎', '贺', '顾', '毛', '郝', '龚', '邵', '万', '钱', '严', '覃', '武', '戴', '莫', '孔', '向', '汤'}
                    # 常见头衔
                    titles = ['先生', '女士', '总', '经理', '主管', '负责人', '老师', '总监', '专员', '助理', '工程师', '顾问', '代表', '经理', '主任', '部长', '科长', '处长', '院长', '校长', '局长']
                    
                    # 检查是否包含职位称呼
                    has_title = any(title in value for title in titles)
                    # 检查第一个字是否是常见姓氏
                    has_surname = len(value) >= 2 and value[0] in surnames
                    # 检查是否是"销售：刘璐"这样的格式
                    has_colon = ':' in value or '：' in value
                    
                    if has_title or has_surname or has_colon:
                        # 处理"销售：刘璐"这样的格式
                        if has_colon:
                            parts = re.split('[：:]', value)
                            if len(parts) == 2:
                                name_part = parts[1].strip()
                                if len(name_part) >= 2 and name_part[0] in surnames:
                                    value = name_part
                        extracted_info[field_name] = value
                        used_values.add(value)
                else:
                    extracted_info[field_name] = value
                    used_values.add(value)
        
        # 额外的智能提取
        self._smart_extraction(text, extracted_info, used_values)
        
        # 后处理：区分客户公司和自己公司
        self._post_process(extracted_info, used_values)
        
        return extracted_info
    
    def _calculate_similarity(self, field_name, value):
        """
        计算字段名和值之间的匹配度
        :param field_name: 字段名
        :param value: 匹配的值
        :return: 匹配度（0-1）
        """
        # 基础匹配度
        similarity = 0.0
        
        # 字段名和值的直接匹配
        field_lower = field_name.lower()
        value_lower = value.lower()
        
        # 检查字段名是否包含在值中，或者值是否包含在字段名中
        if field_lower in value_lower or value_lower in field_lower:
            similarity += 0.5
        
        # 检查字段的关键词是否在值中
        if field_name in self.field_keywords:
            keywords = self.field_keywords[field_name]['keywords']
            for keyword in keywords:
                if keyword.lower() in value_lower:
                    similarity += 0.2
                    break
        
        # 检查值的长度是否合理
        if 2 <= len(value) <= 50:
            similarity += 0.1
        
        # 检查是否是内部分工字段
        internal_fields = ['internal_sales_manager', 'internal_pm', 'internal_delivery_manager', 'internal_pre_sales', 'internal_account_manager']
        if field_name in internal_fields:
            # 检查是否是人名
            surnames = {'张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '高'}
            if len(value) >= 2 and value[0] in surnames:
                similarity += 0.2
        
        # 确保相似度在0-1之间
        return min(1.0, similarity)
    
    def _smart_extraction(self, text, info, used_values):
        """
        智能提取额外的信息
        """
        # 提取电话
        if 'contact_details' not in info or 'phone' not in info:
            phone_match = re.search(r'1[3-9]\d{9}', text)
            if phone_match:
                phone = phone_match.group(0)
                if phone not in used_values:
                    if 'contact_details' not in info:
                        info['contact_details'] = phone
                    else:
                        info['contact_details'] += ' ' + phone
                    used_values.add(phone)
        
        # 提取邮箱
        if 'contact_details' not in info or 'email' not in info:
            email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
            if email_match:
                email = email_match.group(0)
                if email not in used_values:
                    if 'contact_details' not in info:
                        info['contact_details'] = email
                    else:
                        info['contact_details'] += ' ' + email
                    used_values.add(email)
        
        # 从文本中推断行业
        if 'industry' not in info:
            industry_keywords = {
                '互联网': ['互联网', 'IT', '科技', '软件', '电商', '平台'],
                '金融': ['金融', '银行', '保险', '证券', '投资', '基金'],
                '教育': ['教育', '培训', '学校', '大学', '学院'],
                '医疗': ['医疗', '医院', '医药', '健康', '生物'],
                '制造': ['制造', '工厂', '生产', '工业', '机械'],
                '零售': ['零售', '商场', '超市', '门店', '销售'],
                '房地产': ['房地产', '地产', '建筑', '物业', '房产'],
                '汽车': ['汽车', '车企', '车辆', '交通'],
            }
            for industry, keywords in industry_keywords.items():
                for keyword in keywords:
                    if keyword in text:
                        if industry not in used_values:
                            info['industry'] = industry
                            used_values.add(industry)
                        break
                if 'industry' in info:
                    break
        
        # 提取金额/预算
        if 'payment_plan' not in info:
            amount_patterns = [
                r'(\d+(?:\.\d+)?)\s*[万wW]',
                r'金额[:：]\s*(\d+(?:\.\d+)?)',
                r'预算[:：]\s*(\d+(?:\.\d+)?)',
            ]
            for pattern in amount_patterns:
                match = re.search(pattern, text)
                if match:
                    amount = match.group(0)
                    if amount not in used_values:
                        info['payment_plan'] = amount
                        used_values.add(amount)
                    break
    
    def _post_process(self, info, used_values):
        """
        后处理：区分客户公司和自己公司的信息
        """
        # 检查是否有客户相关信息
        has_client_info = False
        for key, value in info.items():
            if any(keyword in str(key) or (isinstance(value, str) and keyword in value) for keyword in ['客户', '甲方', '乙方', '客户公司']):
                has_client_info = True
                break
        
        # 检查是否有内部相关信息
        has_internal_info = False
        for key, value in info.items():
            if any(keyword in str(key) or (isinstance(value, str) and keyword in value) for keyword in ['内部', '我们', '我方', '公司']):
                has_internal_info = True
                break
        
        # 处理部门和联系人信息
        if 'departments' in info:
            # 确保departments字段只包含部门名称，不包含人名
            dept_value = info['departments']
            # 过滤掉可能的人名
            surnames = {'张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '高'}
            # 分割部门列表
            departments = [dept.strip() for dept in dept_value.split('、') if dept.strip()]
            # 过滤掉人名
            filtered_departments = []
            for dept in departments:
                # 检查是否是人名
                is_person = False
                if len(dept) >= 2 and len(dept) <= 4:
                    if dept[0] in surnames:
                        is_person = True
                    if any(title in dept for title in ['先生', '女士', '总', '经理', '主管', '负责人']):
                        is_person = True
                if not is_person:
                    # 检查部门名称是否已经被使用
                    if dept not in used_values:
                        filtered_departments.append(dept)
                        used_values.add(dept)
            if filtered_departments:
                new_dept_value = '、'.join(filtered_departments)
                if new_dept_value not in used_values:
                    info['departments'] = new_dept_value
                    used_values.add(new_dept_value)
                else:
                    del info['departments']
            else:
                del info['departments']
    
    def extract_info(self, text):
        """
        兼容旧接口
        """
        return self.extract_all_fields(text)
    
    def enhance_extraction(self, text):
        """
        增强信息提取
        """
        return self.extract_all_fields(text)
    
    def get_field_similarity(self, extracted_field, target_field):
        """
        计算两个字段名的相似度
        """
        extracted_lower = extracted_field.lower()
        target_lower = target_field.lower()
        
        # 直接包含
        if extracted_lower in target_lower or target_lower in extracted_lower:
            return 1.0
        
        # 关键词匹配
        if target_field in self.field_keywords:
            keywords = self.field_keywords[target_field]['keywords']
            for keyword in keywords:
                if keyword in extracted_field or extracted_field in keyword:
                    return 0.9
        
        return 0.0
