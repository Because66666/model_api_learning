import json
import os
from datetime import datetime
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
from tool import chat_tools, handle_chat_tool_call

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

JSON_DIR = Path("json")
JSON_DIR.mkdir(exist_ok=True)

def save_response_json(response, turn_number):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"chat_{turn_number:03d}_{timestamp}.json"
    filepath = JSON_DIR / filename
    
    response_dict = response.model_dump()
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(response_dict, f, ensure_ascii=False, indent=2)
    
    print(f"\n[响应已保存到: {filepath}]\n")


def main():
    print("=" * 60)
    print("大模型API调用学习工具")
    print("=" * 60)
    print("功能:")
    print("  - 命令行持续对话")
    print("  - 自动保存响应JSON到 ./json/ 目录")
    print("  - 支持工具调用: 文本写入、文本读取")
    print("=" * 60)
    print("输入 'quit' 或 'exit' 退出程序")
    print("=" * 60)
    print()
    
    messages = []
    turn_number = 0
    
    model = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
    print(f"当前模型: {model}\n")
    
    while True:
        user_input = input("你: ").strip()
        
        if user_input.lower() in ['quit', 'exit', '退出']:
            print("\n再见!")
            break
        
        if not user_input:
            continue
        
        messages.append({"role": "user", "content": user_input})
        
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=chat_tools,
                tool_choice="auto"
            )
            
            turn_number += 1
            save_response_json(response, turn_number)
            
            message = response.choices[0].message
            
            if message.content:
                print(f"助手: {message.content}\n")
            
            if message.tool_calls:
                messages.append(message)
                
                for tool_call in message.tool_calls:
                    result = handle_chat_tool_call(tool_call)
                    
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })
                
                follow_up_response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    tools=chat_tools,
                    tool_choice="auto"
                )
                
                turn_number += 1
                save_response_json(follow_up_response, turn_number)
                
                follow_up_message = follow_up_response.choices[0].message
                if follow_up_message.content:
                    print(f"助手: {follow_up_message.content}\n")
                
                messages.append(follow_up_message)
            else:
                messages.append(message)
                
        except Exception as e:
            print(f"\n错误: {str(e)}\n")
            messages.pop()

if __name__ == "__main__":
    main()
