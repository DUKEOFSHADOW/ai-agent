import argparse
import os
from file_processor import FileProcessor
from info_extractor import InfoExtractor
from data_filler import DataFiller

class AgentController:
    """Agent控制器，协调各个模块的工作流程"""
    
    def __init__(self):
        """初始化Agent控制器"""
        self.file_processor = FileProcessor()
        self.info_extractor = InfoExtractor()
        self.data_filler = DataFiller()
    
    def process_file(self, file_path, output_path):
        """
        处理文件并填充数据
        :param file_path: 输入文件路径
        :param output_path: 输出文件路径
        """
        try:
            # 1. 读取文件
            print(f"正在处理文件: {file_path}")
            text = self.file_processor.process_file(file_path)
            
            # 2. 提取信息
            print("正在提取信息...")
            info = self.info_extractor.enhance_extraction(text)
            print("提取的信息:")
            for key, value in info.items():
                print(f"{key}: {value}")
            
            # 3. 填充数据
            print(f"正在填充数据到: {output_path}")
            result_path = self.data_filler.fill_data(info, output_path)
            print(f"处理完成！结果保存在: {result_path}")
            
        except Exception as e:
            print(f"处理过程中出错: {str(e)}")
    
    def create_template(self, output_path):
        """
        创建销服交接表模板
        :param output_path: 输出路径
        """
        try:
            self.data_filler.create_template(output_path)
        except Exception as e:
            print(f"创建模板时出错: {str(e)}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="销服交接AI Agent")
    
    # 子命令
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 处理文件命令
    process_parser = subparsers.add_parser('process', help='处理文件并填充数据')
    process_parser.add_argument('file_path', help='输入文件路径')
    process_parser.add_argument('--output', '-o', default='销服交接_结果.xlsx', help='输出文件路径')
    
    # 创建模板命令
    template_parser = subparsers.add_parser('template', help='创建销服交接表模板')
    template_parser.add_argument('--output', '-o', default='销服交接_模板.xlsx', help='模板输出路径')
    
    args = parser.parse_args()
    
    agent = AgentController()
    
    if args.command == 'process':
        # 检查输入文件是否存在
        if not os.path.exists(args.file_path):
            print(f"错误: 文件不存在: {args.file_path}")
            return
        agent.process_file(args.file_path, args.output)
    elif args.command == 'template':
        agent.create_template(args.output)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
