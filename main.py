"""
乳腺钼靶报告质控系统 - 主入口
"""
import os
import pandas as pd
import time
import logging
from dotenv import load_dotenv
from src.prompt_manager import PromptManager
from src.api_client import APIClient
from src.report_processor import ReportProcessor
from src.evaluator import Evaluator
from src.utils.config_loader import load_yaml_config

# 加载 .env 文件
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MammographyQCSystem:
    """乳腺钼靶报告质控系统"""
    
    def __init__(self):
        """初始化系统组件"""
        # 加载配置
        self.api_config = load_yaml_config('config/api_config.yaml')
        self.eval_config = load_yaml_config('config/evaluation_config.yaml')
        
        # 初始化组件
        self.prompt_manager = PromptManager('prompts')
        self.api_client = APIClient(self.api_config)
        self.report_processor = ReportProcessor()
        self.evaluator = Evaluator(self.eval_config)
        
        logger.info("乳腺钼靶报告质控系统初始化完成")
    
    def process_single_report(self, description: str, conclusion: str, 
                              gt_description: str = "", gt_conclusion: str = "") -> dict:
        """
        处理单份报告
        
        Args:
            description: 初级医生检查描述
            conclusion: 初级医生诊断结论
            gt_description: 审核医师检查描述（用于评估）
            gt_conclusion: 审核医师诊断结论（用于评估）
            
        Returns:
            包含审核结果和评估信息的字典
        """
        # 格式化Prompt
        system_role, user_prompt = self.prompt_manager.format_prompt(
            'quality_check_prompt',
            description=description,
            conclusion=conclusion
        )
        
        # 获取模型参数
        parameters = self.prompt_manager.get_parameters('quality_check_prompt')
        
        # 调用API
        ai_result = self.api_client.call_api(system_role, user_prompt, parameters)
        
        if not ai_result:
            logger.warning("API调用失败，返回空结果")
            return None
        
        # 解析XML结果
        parsed_result = self.report_processor.parse_xml_result(ai_result)
        
        # 评估一致性（如果提供了GT）
        evaluation_results = {}
        if gt_description and gt_conclusion:
            desc_score, desc_level = self.evaluator.evaluate_consistency(
                parsed_result['检查描述'], 
                gt_description
            )
            concl_score, concl_level = self.evaluator.evaluate_consistency(
                parsed_result['诊断结论'], 
                gt_conclusion
            )
            
            evaluation_results = {
                '与审核医师一致性_描述': desc_level,
                '与审核医师一致性_诊断': concl_level,
                '一致性分数_描述': desc_score,
                '一致性分数_诊断': concl_score
            }
        
        # 合并结果
        result = {
            **parsed_result,
            **evaluation_results
        }
        
        return result
    
    def batch_process(self, df: pd.DataFrame, sample_size: int = None) -> pd.DataFrame:
        """
        批量处理报告
        
        Args:
            df: 包含报告数据的DataFrame
            sample_size: 样本数量（None表示处理全部）
            
        Returns:
            包含审核结果的DataFrame
        """
        results_df = df.copy()
        
        # 添加新列
        new_columns = [
            '模型的问题标注', '模型的检查描述', '模型的诊断结论', 
            '模型的审核说明', '与审核医师一致性_描述', 
            '与审核医师一致性_诊断'
        ]
        
        for col in new_columns:
            results_df[col] = None
        
        # 确定处理范围
        if sample_size:
            process_df = results_df.head(sample_size)
            logger.info(f"开始处理前 {sample_size} 份报告...")
        else:
            process_df = results_df
            logger.info(f"开始处理全部 {len(results_df)} 份报告...")
        
        # 逐条处理
        for idx, row in process_df.iterrows():
            description = row['初级医生检查描述']
            conclusion = row['初级医生诊断结论']
            
            if pd.isna(description) and pd.isna(conclusion):
                continue
            
            logger.info(f"处理第 {idx + 1} / {len(process_df)} 份报告...")
            
            # 获取GT数据
            gt_desc = row['审核医师检查描述'] if not pd.isna(row['审核医师检查描述']) else ""
            gt_concl = row['审核医师诊断结论'] if not pd.isna(row['审核医师诊断结论']) else ""
            
            # 处理单份报告
            result = self.process_single_report(
                str(description) if not pd.isna(description) else "",
                str(conclusion) if not pd.isna(conclusion) else "",
                str(gt_desc),
                str(gt_concl)
            )
            
            if result:
                # 填充结果
                results_df.at[idx, '模型的问题标注'] = result.get('问题标注', '')
                results_df.at[idx, '模型的检查描述'] = result.get('检查描述', '')
                results_df.at[idx, '模型的诊断结论'] = result.get('诊断结论', '')
                results_df.at[idx, '模型的审核说明'] = result.get('审核说明', '')
                results_df.at[idx, '与审核医师一致性_描述'] = result.get('与审核医师一致性_描述', '')
                results_df.at[idx, '与审核医师一致性_诊断'] = result.get('与审核医师一致性_诊断', '')
            
            # 避免API限流
            time.sleep(1)
        
        logger.info("批量处理完成")
        return results_df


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
    
    df = pd.read_excel(data_path, sheet_name='处理后数据' if 'processed' in data_path else '示例数据')
    
    logger.info(f"成功读取数据，共 {len(df)} 条记录")
    
    # 先测试2份
    logger.info("开始测试处理前2份报告...")
    results = qc_system.batch_process(df, sample_size=2)
    
    # 保存结果
    results.to_excel(output_path, index=False)
    logger.info(f"结果已保存至: {output_path}")
    
    print("\n处理完成！预览结果：")
    print(results[['患者ID', '模型的问题标注', '与审核医师一致性_描述', '与审核医师一致性_诊断']].head())


if __name__ == "__main__":
    main()
