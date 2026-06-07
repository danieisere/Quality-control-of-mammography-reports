"""
数据预处理脚本 - 拆分Excel报告列
"""
import sys
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.report_processor import ReportProcessor


def main():
    """主函数"""
    # 从环境变量读取路径（如果未配置则使用默认值）
    input_path = os.getenv('RAW_DATA_PATH', "D:\\Desktop\\乳腺钼靶报告-100份(1).xlsx")
    output_path = os.getenv('PROCESSED_DATA_PATH', "data/processed/乳腺钼靶报告-100份(1)-处理后.xlsx")
    
    print("开始预处理数据...")
    print(f"输入文件: {input_path}")
    print(f"输出文件: {output_path}")
    
    # 检查输入文件是否存在
    if not os.path.exists(input_path):
        print(f"❌ 错误：输入文件不存在: {input_path}")
        print("请确保原始Excel文件存在，或在.env文件中配置RAW_DATA_PATH")
        return
    
    # 执行预处理
    processor = ReportProcessor()
    df_result = processor.preprocess_excel(input_path, output_path)
    
    print("\n=== 处理前后数据结构对比 ===")
    print("处理前列名:")
    print(['患者ID', '申请单号', '初级医生报告', '审核医师检查描述', '审核医师诊断结论'])
    print("\n处理后列名:")
    print(df_result.columns.tolist())
    
    # 显示最后5条记录的分割结果预览
    print("\n=== 最后5条记录分割结果预览 ===")
    for i in range(max(0, len(df_result)-5), len(df_result)):
        print(f"\n第{i+1}条记录:")
        desc = str(df_result['初级医生检查描述'].iloc[i])
        concl = str(df_result['初级医生诊断结论'].iloc[i])
        print(f"描述: {desc[:60]}..." if len(desc) > 60 else f"描述: {desc}")
        print(f"结论: {concl[:60]}..." if len(concl) > 60 else f"结论: {concl}")
        print("-" * 80)
    
    print("\n✅ 数据预处理完成！")


if __name__ == "__main__":
    main()