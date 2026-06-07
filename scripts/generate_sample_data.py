"""
生成脱敏示例数据脚本
用于GitHub仓库展示，不包含真实患者信息
"""
import pandas as pd
import random
from datetime import datetime, timedelta


def generate_sample_data(num_records=10):
    """
    生成脱敏的示例乳腺钼靶报告数据
    
    Args:
        num_records: 生成的记录数量
        
    Returns:
        DataFrame包含示例数据
    """
    # 虚构的患者ID
    patient_ids = [f"P{str(i).zfill(4)}" for i in range(1, num_records + 1)]
    
    # 虚构的申请单号
    application_numbers = [f"A2026{str(i).zfill(6)}" for i in range(1, num_records + 1)]
    
    # 虚构的初级医生报告（描述+结论）
    sample_reports = [
        "右乳外上象限见一肿块，大小约2.5cm，边缘模糊，可见细小钙化。左乳未见明显异常。诊断结论：右乳BI-RADS 4a类，建议穿刺活检。",
        "双乳腺体呈不均匀致密型，右乳内下象限可见结节影，大小约1.8cm，边界清。诊断结论：右乳BI-RADS 3类，建议短期随访。",
        "左乳外上象限见多发钙化灶，呈集群分布，范围约3.0cm。右乳未见异常。诊断结论：左乳BI-RADS 4b类，建议进一步检查。",
        "双乳对称，腺体分布均匀，未见明确肿块及异常钙化。诊断结论：双乳BI-RADS 1类，常规筛查。",
        "右乳中央区见一不规则肿块，大小约3.2cm，边缘毛刺，伴皮肤凹陷。诊断结论：右乳BI-RADS 5类，高度怀疑恶性。",
        "左乳外上象限可见不对称致密影，范围约2.0cm，边界欠清。诊断结论：左乳BI-RADS 4a类，建议补充检查。",
        "双乳腺体退化，脂肪型乳腺，未见明显异常。诊断结论：双乳BI-RADS 2类，良性改变。",
        "右乳外上象限见一分叶状肿块，大小约2.8cm，伴腋窝淋巴结肿大。诊断结论：右乳BI-RADS 4c类，建议穿刺。",
        "左乳内上象限可见结构扭曲，范围约1.5cm，伴细小多形性钙化。诊断结论：左乳BI-RADS 4b类，需进一步评估。",
        "双乳未见明确肿块，右乳散在粗大钙化，考虑良性。诊断结论：右乳BI-RADS 2类，左乳BI-RADS 1类。",
    ]
    
    # 虚构的审核医师检查描述
    sample_gt_descriptions = [
        "右乳外上象限可见肿块影，大小约2.3cm，边缘欠清，见细小多形性钙化灶。左乳腺体分布正常，未见异常。",
        "双乳呈不均匀致密型（ACR b型），右乳内下象限见结节影，大小约1.7cm，边界清晰，形态规则。",
        "左乳外上象限见成簇分布的钙化灶，呈细小多形性，分布范围约2.8cm。右乳未见异常征象。",
        "双乳对称，腺体分布均匀，密度正常，未见肿块、钙化或其他异常征象。",
        "右乳中央区见不规则高密度肿块，大小约3.0cm，边缘呈毛刺状，伴局部皮肤增厚凹陷。",
        "左乳外上象限可见片状不对称致密影，范围约1.8cm，边缘模糊，与周围腺体分界不清。",
        "双乳腺体大部分退化，以脂肪组织为主，未见明确肿块或可疑钙化。",
        "右乳外上象限见分叶状高密度肿块，大小约2.6cm，右侧腋窝见肿大淋巴结，短径约1.2cm。",
        "左乳内上象限可见局灶性结构扭曲，范围约1.3cm，伴群集分布的细小钙化。",
        "双乳未见明确占位性病变，右乳见散在粗大钙化灶，形态规则，考虑血管性或纤维腺瘤钙化。",
    ]
    
    # 虚构的审核医师诊断结论
    sample_gt_conclusions = [
        "右乳BI-RADS 4a类（低度可疑恶性），建议超声引导下穿刺活检。",
        "右乳BI-RADS 3类（可能良性），建议6个月后复查。",
        "左乳BI-RADS 4b类（中度可疑恶性），建议立体定位穿刺活检。",
        "双乳BI-RADS 1类（阴性），建议继续常规年度筛查。",
        "右乳BI-RADS 5类（高度可疑恶性），建议尽快穿刺活检或手术。",
        "左乳BI-RADS 4a类（低度可疑恶性），建议补充乳腺超声检查。",
        "双乳BI-RADS 2类（良性发现），建议继续常规筛查。",
        "右乳BI-RADS 4c类（高度可疑恶性），建议穿刺活检；右侧腋窝淋巴结转移待排。",
        "左乳BI-RADS 4b类（中度可疑恶性），建议进一步影像学评估或穿刺。",
        "右乳BI-RADS 2类（良性钙化），左乳BI-RADS 1类（阴性），建议常规随访。",
    ]
    
    # 确保数据长度一致
    if num_records > len(sample_reports):
        # 如果需要的记录数超过样本，循环使用
        sample_reports = (sample_reports * (num_records // len(sample_reports) + 1))[:num_records]
        sample_gt_descriptions = (sample_gt_descriptions * (num_records // len(sample_gt_descriptions) + 1))[:num_records]
        sample_gt_conclusions = (sample_gt_conclusions * (num_records // len(sample_gt_conclusions) + 1))[:num_records]
    else:
        sample_reports = sample_reports[:num_records]
        sample_gt_descriptions = sample_gt_descriptions[:num_records]
        sample_gt_conclusions = sample_gt_conclusions[:num_records]
    
    # 创建DataFrame
    df = pd.DataFrame({
        '患者ID': patient_ids,
        '申请单号': application_numbers,
        '初级医生报告': sample_reports,
        '审核医师检查描述': sample_gt_descriptions,
        '审核医师诊断结论': sample_gt_conclusions
    })
    
    return df


def main():
    """主函数"""
    print("生成脱敏示例数据...")
    
    # 生成10条示例数据
    df_sample = generate_sample_data(num_records=10)
    
    # 保存到示例数据目录
    output_path = "data/sample/sample_data.xlsx"
    
    # 确保目录存在
    import os
    os.makedirs("data/sample", exist_ok=True)
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df_sample.to_excel(writer, sheet_name='示例数据', index=False)
        
        # 调整列宽
        worksheet = writer.sheets['示例数据']
        column_widths = {
            'A': 12,   # 患者ID
            'B': 15,   # 申请单号
            'C': 60,   # 初级医生报告
            'D': 60,   # 审核医师检查描述
            'E': 50    # 审核医师诊断结论
        }
        
        for col, width in column_widths.items():
            worksheet.column_dimensions[col].width = width
    
    print(f"✅ 示例数据已生成: {output_path}")
    print(f"   记录数: {len(df_sample)}")
    print(f"\n⚠️  重要提示：")
    print(f"   - 此数据为完全虚构的示例，不包含任何真实患者信息")
    print(f"   - 可用于GitHub仓库展示和代码测试")
    print(f"   - 真实数据请放在 data/raw/ 目录（已被.gitignore排除）")
    
    # 显示前3条数据预览
    print("\n=== 数据预览（前3条）===")
    for i in range(min(3, len(df_sample))):
        print(f"\n记录 {i+1}:")
        print(f"  患者ID: {df_sample['患者ID'].iloc[i]}")
        print(f"  初级医生报告: {df_sample['初级医生报告'].iloc[i][:50]}...")
        print(f"  审核医师诊断: {df_sample['审核医师诊断结论'].iloc[i]}")


if __name__ == "__main__":
    main()
