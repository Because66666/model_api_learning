import json
import os
from datetime import datetime
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
from tool import response_tools, handle_response_tool_call

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

JSON_DIR = Path("json")
JSON_DIR.mkdir(exist_ok=True)

def save_response_json(response, turn_number, response_type="response"):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{response_type}_{turn_number:03d}_{timestamp}.json"
    filepath = JSON_DIR / filename
    
    response_dict = response.model_dump()
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(response_dict, f, ensure_ascii=False, indent=2)
    
    print(f"\n[{response_type}已保存到：{filepath}]\n")

def main():
    print("=" * 60)
    print("大模型 Responses API 调用学习工具")
    print("=" * 60)
    print("功能:")
    print("  - 命令行持续对话")
    print("  - 自动保存响应 JSON 到 ./json/ 目录")
    print("  - 支持工具调用：文本写入、文本读取")
    print("  - 使用 Responses API，通过 previous_response_id 管理上下文")
    print("=" * 60)
    print("输入 'quit' 或 'exit' 退出程序")
    print("=" * 60)
    print()
    
    previous_response_id = None
    turn_number = 0
    
    model = os.getenv("MODEL_NAME", "gpt-4o")
    print(f"当前模型：{model}\n")
    
    while True:
        user_input = input("你：").strip()
        
        if user_input.lower() in ['quit', 'exit', '退出']:
            print("\n再见!")
            break
        
        if not user_input:
            continue
        
        try:
            if previous_response_id:
                response = client.responses.create(
                    model=model,
                    input=user_input,
                    tools=response_tools,
                    previous_response_id=previous_response_id
                )
            else:
                response = client.responses.create(
                    model=model,
                    input=user_input,
                    tools=response_tools
                )
            
            turn_number += 1
            save_response_json(response, turn_number, "response")
            
            if response.output:
                for output_item in response.output:
                    if output_item.type == "message":
                        for content_item in output_item.content:
                            if content_item.type == "output_text":
                                print(f"助手：{content_item.text}\n")
                    elif output_item.type == "function_call":
                        result = handle_response_tool_call(output_item)
                        
                        tool_response = client.responses.create(
                            model=model,
                            input=[{
                                "type": "function_call_output",
                                "call_id": output_item.call_id,
                                "output": result
                            }],
                            previous_response_id=response.id
                        )
                        
                        turn_number += 1
                        save_response_json(tool_response, turn_number, "tool_response")
                        
                        if tool_response.output:
                            for tool_output in tool_response.output:
                                if tool_output.type == "message":
                                    for content_item in tool_output.content:
                                        if content_item.type == "output_text":
                                            print(f"助手：{content_item.text}\n")
                        
                        previous_response_id = tool_response.id
                    else:
                        print(f"[输出类型：{output_item.type}]\n")
            
            previous_response_id = response.id
            
        except Exception as e:
            print(f"\n错误：{str(e)}\n")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()
