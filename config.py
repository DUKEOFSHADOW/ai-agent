# 配置文件，支持后续的升级和更改

class Config:
    """配置类"""
    
    # 文件处理配置
    FILE_PROCESSOR = {
        'supported_formats': ['.pdf', '.docx', '.pptx', '.txt', '.md', '.log'],
        'encoding': 'utf-8',
        'fallback_encoding': 'gbk'
    }
    
    # 信息提取配置
    INFO_EXTRACTOR = {
        'patterns': {
            # 客户姓名
            'client_name': [
                r'客户姓名[:：]\s*([^\n]+)',
                r'联系人[:：]\s*([^\n]+)',
                r'姓名[:：]\s*([^\n]+)'
            ],
            # 公司名称
            'company': [
                r'公司名称[:：]\s*([^\n]+)',
                r'公司[:：]\s*([^\n]+)',
                r'单位[:：]\s*([^\n]+)'
            ],
            # 联系电话
            'phone': [
                r'联系电话[:：]\s*([^\n]+)',
                r'电话[:：]\s*([^\n]+)',
                r'手机[:：]\s*([^\n]+)',
                r'\b1[3-9]\d{9}\b'
            ],
            # 邮箱
            'email': [
                r'邮箱[:：]\s*([^\n]+)',
                r'电子邮件[:：]\s*([^\n]+)',
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
            ],
            # 项目名称
            'project_name': [
                r'项目名称[:：]\s*([^\n]+)',
                r'项目[:：]\s*([^\n]+)',
                r'名称[:：]\s*([^\n]+)'
            ],
            # 项目需求
            'project_requirement': [
                r'需求[:：]\s*([^\n]+)',
                r'项目需求[:：]\s*([^\n]+)',
                r'要求[:：]\s*([^\n]+)'
            ],
            # 预算
            'budget': [
                r'预算[:：]\s*([^\n]+)',
                r'金额[:：]\s*([^\n]+)',
                r'费用[:：]\s*([^\n]+)',
                r'\b\d+(\.\d+)?\s*万?\s*元\b'
            ],
            # 销售阶段
            'sales_stage': [
                r'阶段[:：]\s*([^\n]+)',
                r'销售阶段[:：]\s*([^\n]+)',
                r'进展[:：]\s*([^\n]+)'
            ],
            # 沟通记录
            'communication_record': [
                r'沟通记录[:：]\s*([^\n]+)',
                r'备注[:：]\s*([^\n]+)',
                r'说明[:：]\s*([^\n]+)'
            ]
        },
        'industries': ['科技', '互联网', '金融', '教育', '医疗', '制造', '零售', '服务']
    }
    
    # 数据填充配置
    DATA_FILLER = {
        'field_mapping': {
            'client_name': '客户姓名',
            'company': '公司名称',
            'phone': '联系电话',
            'email': '邮箱',
            'project_name': '项目名称',
            'project_requirement': '项目需求',
            'budget': '预算',
            'sales_stage': '销售阶段',
            'communication_record': '沟通记录'
        },
        'default_template': '销服交接.xlsx',
        'default_output': '销服交接_结果.xlsx'
    }
    
    # 用户界面配置
    UI = {
        'encoding': 'utf-8',
        'log_level': 'info'
    }
