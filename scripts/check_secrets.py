#!/usr/bin/env python3
"""
安全检查脚本 - 在提交Git前检查是否有敏感信息
"""
import os
import re
import sys

# 敏感信息模式
SENSITIVE_PATTERNS = [
    # API密钥模式
    (r'sk-[a-zA-Z0-9]{48,}', 'API密钥'),
    (r'AI_API_KEY\s*=\s*["\']?sk-[a-zA-Z0-9]+', 'API密钥配置'),
    
    # 常见密钥格式
    (r'api[_-]?key\s*[:=]\s*["\']?[a-zA-Z0-9]{20,}', 'API密钥'),
    (r'secret[_-]?key\s*[:=]\s*["\']?[a-zA-Z0-9]{20,}', '密钥'),
    (r'access[_-]?token\s*[:=]\s*["\']?[a-zA-Z0-9]{20,}', '访问令牌'),
    
    # 数据库连接字符串
    (r'mysql://[^:]+:[^@]+@', '数据库密码'),
    (r'postgres://[^:]+:[^@]+@', '数据库密码'),
    
    # 微信密钥
    (r'wx[a-zA-Z0-9]{16,}', '微信AppID'),
]

# 需要检查的文件扩展名
CHECK_EXTENSIONS = ['.py', '.md', '.txt', '.json', '.yml', '.yaml', '.sh', '.bat', '.env']

# 排除检查的文件
EXCLUDE_FILES = [
    '.env.example',
    'check_secrets.py',
    'README_GITHUB.md',
    '.gitignore'
]

# 排除检查的目录
EXCLUDE_DIRS = [
    'node_modules',
    '__pycache__',
    '.git',
    'venv',
    'env',
    '.venv',
    'dist',
    'build'
]

def should_check_file(filepath):
    """判断文件是否需要检查"""
    # 检查文件名
    filename = os.path.basename(filepath)
    if filename in EXCLUDE_FILES:
        return False
    
    # 检查扩展名
    _, ext = os.path.splitext(filepath)
    if ext not in CHECK_EXTENSIONS:
        return False
    
    # 检查目录
    for exclude_dir in EXCLUDE_DIRS:
        if exclude_dir in filepath.split(os.sep):
            return False
    
    return True

def check_file(filepath):
    """检查单个文件"""
    issues = []
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
            for pattern, desc in SENSITIVE_PATTERNS:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    # 计算行号
                    line_num = content[:match.start()].count('\n') + 1
                    matched_text = match.group()
                    
                    # 检查是否是占位符
                    if ('your_' in matched_text.lower() or 
                        'xxxx' in matched_text.lower() or
                        'password@' in matched_text.lower() or
                        'user:password' in matched_text.lower() or
                        'example' in matched_text.lower()):
                        continue
                    
                    issues.append({
                        'file': filepath,
                        'line': line_num,
                        'type': desc,
                        'text': matched_text[:50] + '...' if len(matched_text) > 50 else matched_text
                    })
    
    except Exception as e:
        print(f"⚠️  无法读取文件 {filepath}: {e}")
    
    return issues

def main():
    """主函数"""
    print("=" * 70)
    print("🔒 安全检查：扫描敏感信息")
    print("=" * 70)
    print()
    
    # 获取项目根目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    print(f"📁 扫描目录: {project_root}")
    print()
    
    all_issues = []
    file_count = 0
    
    # 遍历所有文件
    for root, dirs, files in os.walk(project_root):
        # 过滤排除的目录
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for filename in files:
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, project_root)
            
            if should_check_file(filepath):
                file_count += 1
                issues = check_file(filepath)
                if issues:
                    all_issues.extend(issues)
    
    print(f"✅ 已扫描 {file_count} 个文件")
    print()
    
    # 输出结果
    if all_issues:
        print("=" * 70)
        print(f"⚠️  发现 {len(all_issues)} 个潜在的敏感信息！")
        print("=" * 70)
        print()
        
        for i, issue in enumerate(all_issues, 1):
            rel_path = os.path.relpath(issue['file'], project_root)
            print(f"{i}. {rel_path}:{issue['line']}")
            print(f"   类型: {issue['type']}")
            print(f"   内容: {issue['text']}")
            print()
        
        print("=" * 70)
        print("🚨 警告：请在提交前移除这些敏感信息！")
        print("=" * 70)
        print()
        print("建议操作：")
        print("1. 将敏感信息移到 .env 文件中")
        print("2. 确保 .env 文件在 .gitignore 中")
        print("3. 使用环境变量读取配置")
        print("4. 在 .env.example 中使用占位符")
        print()
        
        return 1  # 返回错误码
    
    else:
        print("=" * 70)
        print("✅ 未发现敏感信息，可以安全提交！")
        print("=" * 70)
        print()
        
        return 0  # 返回成功码

if __name__ == '__main__':
    sys.exit(main())
