"""
加载Hugging Face客服数据集并导入到知识库
"""
import sys
import json
from datasets import load_dataset
from datetime import datetime

print("=" * 70)
print("📚 加载Hugging Face客服数据集")
print("=" * 70)

try:
    print("\n📥 正在从Hugging Face下载数据集...")
    print("数据集: ai-training-datasets/customer-service")
    
    # 加载数据集
    dataset = load_dataset("ai-training-datasets/customer-service")
    
    print(f"✅ 数据集加载成功！")
    print(f"📊 数据集信息:")
    print(f"   可用分割: {list(dataset.keys())}")
    
    # 获取训练集
    if 'train' in dataset:
        train_data = dataset['train']
        print(f"   训练集大小: {len(train_data)} 条")
        
        # 查看数据结构
        if len(train_data) > 0:
            sample = train_data[0]
            print(f"\n📝 数据示例:")
            for key, value in sample.items():
                value_str = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                print(f"   {key}: {value_str}")
        
        # 转换为知识库格式
        print(f"\n🔄 转换为知识库格式...")
        
        knowledge_items = []
        faq_items = []
        
        # 根据数据集结构提取内容
        for i, item in enumerate(train_data):
            # 检查是否有conversations字段
            if 'conversations' in item and isinstance(item['conversations'], list):
                conversations = item['conversations']
                
                print(f"\n📦 处理 {len(conversations)} 个对话...")
                
                # 从每个对话中提取问答对
                for conv_idx, conversation in enumerate(conversations):
                    problem = conversation.get('problem', '未知问题')
                    customer_type = conversation.get('customer_type', '客户')
                    dialogue = conversation.get('dialogue', [])
                    
                    if not dialogue:
                        continue
                    
                    # 提取第一轮对话作为FAQ
                    customer_msg = None
                    agent_msg = None
                    
                    for turn in dialogue:
                        if turn.get('role') == 'customer' and not customer_msg:
                            customer_msg = turn.get('text', '')
                        elif turn.get('role') == 'agent' and customer_msg and not agent_msg:
                            agent_msg = turn.get('text', '')
                            break
                    
                    if customer_msg and agent_msg:
                        faq = {
                            'id': len(faq_items) + 1000,
                            'question': customer_msg[:500],
                            'answer': agent_msg[:2000],
                            'category': f"客服场景-{problem}",
                            'tags': f"客服,{problem},{customer_type}",
                            'hit_count': 0,
                            'is_active': True
                        }
                        faq_items.append(faq)
                        
                        # 限制总数量
                        if len(faq_items) >= 50:
                            print(f"✅ 已提取 50 条FAQ，停止处理")
                            break
                    
                    if len(faq_items) >= 50:
                        break
        
        print(f"✅ 转换完成！")
        print(f"   FAQ条目: {len(faq_items)} 条")
        
        # 保存为JSON文件
        output_file = 'dataset_import.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'faqs': faq_items,
                'import_time': datetime.now().isoformat(),
                'source': 'ai-training-datasets/customer-service'
            }, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 数据已保存到: {output_file}")
        print(f"\n📋 前3条FAQ预览:")
        for i, faq in enumerate(faq_items[:3], 1):
            print(f"\n{i}. Q: {faq['question'][:80]}...")
            print(f"   A: {faq['answer'][:80]}...")
        
        print(f"\n✅ 数据集处理完成！")
        print(f"📝 下一步: 运行数据集集成脚本将数据导入系统")
        
    else:
        print("⚠️  数据集中没有train分割")
        print(f"可用分割: {list(dataset.keys())}")

except Exception as e:
    print(f"\n❌ 加载失败: {str(e)}")
    print(f"\n💡 可能的原因:")
    print(f"   1. 网络连接问题")
    print(f"   2. 数据集名称错误")
    print(f"   3. 需要Hugging Face账号认证")
    print(f"\n🔧 建议:")
    print(f"   1. 检查网络连接")
    print(f"   2. 尝试其他数据集: 'FreedomIntelligence/ALaRM'")
    print(f"   3. 使用 huggingface-cli login 登录")
    sys.exit(1)

print("=" * 70)
