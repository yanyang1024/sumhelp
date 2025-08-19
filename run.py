#!/usr/bin/env python3
"""
智能摘要生成器启动脚本
支持简化模式和完整模式
"""

import argparse
import sys
import os

def main():
    parser = argparse.ArgumentParser(description="智能摘要生成器")
    parser.add_argument(
        "--mode", 
        choices=["simple", "full"], 
        default="simple",
        help="运行模式：simple(简化版) 或 full(完整版)"
    )
    parser.add_argument(
        "--port", 
        type=int, 
        default=7860,
        help="服务端口号"
    )
    parser.add_argument(
        "--host", 
        default="0.0.0.0",
        help="服务主机地址"
    )
    parser.add_argument(
        "--share", 
        action="store_true",
        help="是否生成公共链接"
    )
    
    args = parser.parse_args()
    
    print(f"🚀 启动智能摘要生成器 - {args.mode}模式")
    print(f"📍 服务地址: http://{args.host}:{args.port}")
    
    if args.mode == "simple":
        print("📝 使用简化模式（无需GPU）")
        try:
            from simple_app import create_interface
            demo = create_interface()
            demo.launch(
                server_name=args.host,
                server_port=args.port,
                share=args.share,
                show_error=True
            )
        except ImportError as e:
            print(f"❌ 导入失败: {e}")
            print("请确保已安装所需依赖: pip install -r requirements.txt")
            sys.exit(1)
    
    elif args.mode == "full":
        print("🔧 使用完整模式（需要GPU）")
        try:
            from app import create_interface
            demo = create_interface()
            demo.launch(
                server_name=args.host,
                server_port=args.port,
                share=args.share,
                show_error=True
            )
        except ImportError as e:
            print(f"❌ 导入失败: {e}")
            print("请确保已安装完整依赖并检查GPU环境")
            sys.exit(1)

if __name__ == "__main__":
    main() 