import os
import PyPDF2
from docx import Document
from pptx import Presentation

class FileProcessor:
    """文件处理模块，支持多种文件格式的读取"""
    
    def __init__(self):
        """初始化文件处理器"""
        pass
    
    def process_file(self, file_path):
        """
        处理文件，根据文件类型调用相应的解析器
        :param file_path: 文件路径
        :return: 提取的文本内容
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 获取文件扩展名
        file_ext = os.path.splitext(file_path)[1].lower()
        
        # 根据文件扩展名调用相应的解析器
        if file_ext == '.pdf':
            return self._process_pdf(file_path)
        elif file_ext == '.docx':
            return self._process_docx(file_path)
        elif file_ext == '.pptx':
            return self._process_pptx(file_path)
        elif file_ext in ['.txt', '.md', '.log']:
            return self._process_text(file_path)
        elif file_ext in ['.mp3', '.wav', '.m4a']:
            return self._process_audio(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    def _process_pdf(self, file_path):
        """
        处理PDF文件
        :param file_path: PDF文件路径
        :return: 提取的文本内容
        """
        text = []
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page_num in range(len(reader.pages)):
                    page = reader.pages[page_num]
                    text.append(page.extract_text())
            return '\n'.join(text)
        except Exception as e:
            raise Exception(f"处理PDF文件时出错: {str(e)}")
    
    def _process_docx(self, file_path):
        """
        处理Word文件
        :param file_path: Word文件路径
        :return: 提取的文本内容
        """
        text = []
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text.append(paragraph.text)
            return '\n'.join(text)
        except Exception as e:
            raise Exception(f"处理Word文件时出错: {str(e)}")
    
    def _process_pptx(self, file_path):
        """
        处理PPT文件
        :param file_path: PPT文件路径
        :return: 提取的文本内容
        """
        text = []
        try:
            prs = Presentation(file_path)
            for slide in prs.slides:
                for shape in slide.shapes:
                    # 提取形状中的文本
                    if hasattr(shape, 'text'):
                        text.append(shape.text)
                    # 提取表格中的文本
                    # 避免处理GraphicFrame形状，它有table属性但不是真正的表格
                    shape_type = type(shape).__name__
                    if shape_type != 'GraphicFrame' and hasattr(shape, 'table'):
                        try:
                            table = shape.table
                            for row in table.rows:
                                for cell in row.cells:
                                    if cell.text:
                                        text.append(cell.text)
                        except Exception:
                            pass
                    # 提取组形状中的子形状的文本
                    if hasattr(shape, 'shapes'):
                        for sub_shape in shape.shapes:
                            if hasattr(sub_shape, 'text'):
                                text.append(sub_shape.text)
            return '\n'.join(text)
        except Exception as e:
            raise Exception(f"处理PPT文件时出错: {str(e)}")
    
    def _process_text(self, file_path):
        """
        处理文本文件
        :param file_path: 文本文件路径
        :return: 提取的文本内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # 尝试使用其他编码
            with open(file_path, 'r', encoding='gbk') as file:
                return file.read()
        except Exception as e:
            raise Exception(f"处理文本文件时出错: {str(e)}")
    
    def _process_audio(self, file_path):
        """
        处理语音文件
        :param file_path: 语音文件路径
        :return: 提取的文本内容
        """
        try:
            import speech_recognition as sr
            from pydub import AudioSegment
            
            # 加载语音文件
            audio = AudioSegment.from_file(file_path)
            
            # 转换为wav格式
            wav_path = file_path + ".wav"
            audio.export(wav_path, format="wav")
            
            # 使用SpeechRecognition进行语音识别
            r = sr.Recognizer()
            with sr.AudioFile(wav_path) as source:
                audio_data = r.record(source)
                text = r.recognize_google(audio_data, language="zh-CN")
            
            # 删除临时文件
            os.remove(wav_path)
            
            return text
        except Exception as e:
            raise Exception(f"处理语音文件时出错: {str(e)}")
