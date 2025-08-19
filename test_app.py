#!/usr/bin/env python3
"""
测试脚本 - 验证智能摘要生成器功能
"""

import json
import tempfile
import os
from simple_app import SimpleSummaryGenerator, process_input

def test_vlm_summarize():
    """测试VLM归纳功能"""
    print("🧪 测试VLM归纳功能...")
    
    generator = SimpleSummaryGenerator()
    
    # 测试元数据
    meta = {
        "title": "测试图表",
        "description": "这是一个测试图表"
    }
    meta_str = json.dumps(meta, ensure_ascii=False)
    
    # 创建临时图片文件
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        # 创建一个简单的测试图片（这里只是占位符）
        f.write(b"fake_image_data")
        temp_path = f.name
    
    try:
        summary = generator.mock_vlm_summarize(meta_str, temp_path)
        print(f"✅ VLM归纳结果: {summary}")
        return True
    except Exception as e:
        print(f"❌ VLM归纳失败: {e}")
        return False
    finally:
        os.unlink(temp_path)

def test_llm_generate():
    """测试LLM生成功能"""
    print("🧪 测试LLM生成功能...")
    
    generator = SimpleSummaryGenerator()
    
    criteria = "请基于数据趋势进行分析"
    summary = "图表分析：测试图表显示这是一个测试图表，数据趋势呈现明显变化。"
    history = []
    hint = ""
    
    try:
        result = generator.mock_llm_generate(criteria, summary, history, hint)
        print(f"✅ LLM生成结果: {result}")
        return True
    except Exception as e:
        print(f"❌ LLM生成失败: {e}")
        return False

def test_process_input():
    """测试完整处理流程"""
    print("🧪 测试完整处理流程...")
    
    # 测试数据
    meta_json = json.dumps({
        "title": "测试分析",
        "description": "测试数据分析"
    }, ensure_ascii=False)
    
    criteria = "请进行数据分析"
    history = []
    hint = ""
    
    # 创建临时图片文件
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(b"fake_image_data")
        temp_path = f.name
    
    try:
        with open(temp_path, 'rb') as f:
            chart_file = f.read()
        
        new_history, summary, _ = process_input(meta_json, chart_file, criteria, history, hint)
        
        print(f"✅ 处理结果:")
        print(f"   摘要: {summary}")
        print(f"   历史: {new_history}")
        return True
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        return False
    finally:
        os.unlink(temp_path)

def test_modify_function():
    """测试修改功能"""
    print("🧪 测试修改功能...")
    
    # 测试数据
    meta_json = json.dumps({
        "title": "测试分析",
        "description": "测试数据分析"
    }, ensure_ascii=False)
    
    criteria = "请进行数据分析"
    history = ["第一段内容"]
    modification = "请更详细地分析数据趋势"
    
    # 创建临时图片文件
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(b"fake_image_data")
        temp_path = f.name
    
    try:
        with open(temp_path, 'rb') as f:
            chart_file = f.read()
        
        from simple_app import modify_section
        new_history, summary, _ = modify_section(meta_json, chart_file, criteria, history, modification)
        
        print(f"✅ 修改结果:")
        print(f"   摘要: {summary}")
        print(f"   新历史: {new_history}")
        return True
    except Exception as e:
        print(f"❌ 修改失败: {e}")
        return False
    finally:
        os.unlink(temp_path)

def main():
    """运行所有测试"""
    print("🚀 开始测试智能摘要生成器...")
    print("=" * 50)
    
    tests = [
        test_vlm_summarize,
        test_llm_generate,
        test_process_input,
        test_modify_function
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ 测试异常: {e}")
        print("-" * 30)
    
    print("=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！")
        return True
    else:
        print("⚠️ 部分测试失败，请检查代码")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 