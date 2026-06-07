"""
批量审核脚本 - 执行乳腺钼靶报告批量质控
"""
import sys
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import MammographyQCSystem
import pandas as pd
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """主函数"""
    # 初始化系统
    qc_system = MammographyQCSystem()
    
    # 从环境变量读取数据路径（如果未配置则使用默认值）
    data_path = os.getenv('PROCESSED_DATA_PATH', 'data/processed/乳腺钼靶报告-100份(1)-处理后.xlsx')
    output_path = os.getenv('OUTPUT_PATH', 'data/output/乳腺钼靶报告_审核结果.xlsx')
    
    # 如果默认路径不存在，尝试使用示例数据
    if not os.path.exists(data_path):
        logger.warning(f"默认数据文件不存在: {data_path}")
        
        # 尝试使用示例数据
        sample_data_path = 'data/sample/sample_data.xlsx'
        if os.path.exists(sample_data_path):
            logger.info(f"✅ 检测到示例数据: {sample_data_path}")
            logger.info("使用示例数据进行测试演示")
            data_path = sample_data_path
            # 输出也保存到sample目录
            output_path = 'data/sample/sample_output.xlsx'
        else:
            logger.error(f"❌ 数据文件不存在: {data_path}")
            logger.info("\n请选择以下操作之一：")
            logger.info("1. 运行 python scripts/generate_sample_data.py 生成示例数据")
            logger.info("2. 将真实数据放入 data/raw/ 目录，然后运行 python scripts/preprocess_data.py")
            logger.info("3. 在 .env 文件中配置 PROCESSED_DATA_PATH")
            return
    
    # 根据文件路径动态选择 sheet 名称
    sheet_name = '处理后数据' if 'processed' in data_path else '示例数据'
    df = pd.read_excel(data_path, sheet_name=sheet_name)
    logger.info(f"成功读取数据，共 {len(df)} 条记录")
    
    # 询问用户处理范围
    print("\n请选择处理模式:")
    print("1. 测试模式（处理前2份）")
    print("2. 小批量模式（处理前10份）")
    print("3. 全量模式（处理全部）")
    
    choice = input("\n请输入选择 (1/2/3): ").strip()
    
    if choice == '1':
        sample_size = 2
    elif choice == '2':
        sample_size = 10
    elif choice == '3':
        sample_size = None
    else:
        logger.warning("无效选择，使用测试模式")
        sample_size = 2
    
    # 执行批量处理
    results = qc_system.batch_process(df, sample_size=sample_size)
    
    # 保存结果
    results.to_excel(output_path, index=False)
    logger.info(f"结果已保存至: {output_path}")
    
    # 显示统计信息
    print("\n=== 处理结果统计 ===")
    print(f"总处理数量: {len(results)}")
    
    if '与审核医师一致性_描述' in results.columns:
        valid_results = results[results['与审核医师一致性_描述'].notna()]
        print(f"有效评估数量: {len(valid_results)}")
        
        if len(valid_results) > 0:
            consistency_desc = valid_results['与审核医师一致性_描述'].value_counts()
            consistency_concl = valid_results['与审核医师一致性_诊断'].value_counts()
            
            print("\n描述部分一致性分布:")
            print(consistency_desc)
            print("\n诊断结论一致性分布:")
            print(consistency_concl)
    
    print("\n✅ 批量审核完成！")


if __name__ == "__main__":
    main()
