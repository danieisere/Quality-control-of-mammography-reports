"""
报告处理器 - 负责解析和处理乳腺钼靶报告
"""
import re
import pandas as pd
from typing import Tuple, Dict


class ReportProcessor:
    """乳腺钼靶报告处理器"""
    
    @staticmethod
    def split_report(report_text: str) -> Tuple[str, str]:
        """
        将报告分割为描述和结论两部分
        
        Args:
            report_text: 完整报告文本
            
        Returns:
            (description, conclusion) 元组
        """
        if pd.isna(report_text) or report_text == '':
            return '', ''
        
        # 使用正则表达式分割，基于"诊断结论:"关键词
        pattern = r'(\s*诊断结论:\s*)'
        parts = re.split(pattern, report_text, maxsplit=1)
        
        if len(parts) >= 3:
            description = parts[0].strip()
            conclusion = parts[2].strip()
            return description, conclusion
        else:
            # 如果没有找到分割点，将整个内容作为描述
            return report_text.strip(), ''
    
    @staticmethod
    def parse_xml_result(xml_text: str) -> Dict[str, str]:
        """
        解析XML格式的审核结果
        
        Args:
            xml_text: XML格式的文本
            
        Returns:
            包含各个字段的字典
        """
        result = {
            '问题标注': '',
            '检查描述': '',
            '诊断结论': '',
            '审核说明': ''
        }
        
        # 提取各个字段
        patterns = {
            '问题标注': r'<问题标注>(.*?)</问题标注>',
            '检查描述': r'<检查描述>(.*?)</检查描述>',
            '诊断结论': r'<诊断结论>(.*?)</诊断结论>',
            '审核说明': r'<审核说明>(.*?)</审核说明>'
        }
        
        for field, pattern in patterns.items():
            match = re.search(pattern, xml_text, re.DOTALL)
            if match:
                result[field] = match.group(1).strip()
        
        return result
    
    @staticmethod
    def preprocess_excel(input_path: str, output_path: str):
        """
        预处理Excel数据，拆分报告列
        
        Args:
            input_path: 输入Excel文件路径
            output_path: 输出Excel文件路径
        """
        df = pd.read_excel(input_path)
        
        # 应用分割函数
        df[['初级医生检查描述', '初级医生诊断结论']] = df.apply(
            lambda row: pd.Series(ReportProcessor.split_report(row['初级医生报告'])),
            axis=1
        )
        
        # 重新排列列顺序
        new_column_order = [
            '患者ID', '申请单号', 
            '初级医生检查描述', '初级医生诊断结论',
            '审核医师检查描述', '审核医师诊断结论'
        ]
        
        df_reorganized = df[new_column_order].copy()
        
        # 保存处理后的数据
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df_reorganized.to_excel(writer, sheet_name='处理后数据', index=False)
            
            # 调整列宽
            worksheet = writer.sheets['处理后数据']
            column_widths = {
                'A': 12, 'B': 12,
                'C': 50, 'D': 50,
                'E': 50, 'F': 50
            }
            
            for col, width in column_widths.items():
                worksheet.column_dimensions[col].width = width
        
        print(f"处理后的文件已保存至: {output_path}")
        return df_reorganized
