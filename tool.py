import json
from typing import Any, Dict, Optional, cast
from openai.types.chat import ChatCompletionToolParam
from openai.types.responses import FunctionToolParam, ToolParam


def write_text_file(file_path: str, content: str) -> str:
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"成功写入文件：{file_path}"
    except Exception as e:
        return f"写入文件失败：{str(e)}"

def read_text_file(file_path: str) -> str:
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return f"文件内容:\n{content}"
    except FileNotFoundError:
        return f"文件不存在：{file_path}"
    except Exception as e:
        return f"读取文件失败：{str(e)}"

def read_working_fold()->str:
    """
    读取当前工作目录下的所有文件。扁平化文件管理，不含子文件夹。
    """
    import os
    files = os.listdir('./workspace')
    files_str = '\n'.join(files)
    return f"当前工作目录下的所有文件：{files_str}" 


tool_list = [
    {
        "name": "write_text_file",
        "description": "将文本内容写入指定文件",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "要写入的文件名称"
                },
                "content": {
                    "type": "string",
                    "description": "要写入的文本内容"
                }
            },
            "required": ["file_path", "content"]
        }
    },
    {
        "name": "read_text_file",
        "description": "读取指定文件的文本内容",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "要读取的文件名称"
                }
            },
            "required": ["file_path"]
        }
    },
    {
        "name": "read_working_fold",
        "description": "读取当前工作目录下的所有文件。默认不含子文件夹。",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
]

chat_tools: list[ChatCompletionToolParam] = cast(list[ChatCompletionToolParam], [
    {
        "type": "function",
        "function": tool
    }
    for tool in tool_list
])

response_tools: list[ToolParam] = cast(list[ToolParam], [
    {
        "type": "function",
        **tool
    }
    for tool in tool_list
]) + cast(list[ToolParam], [
    {
        "type": "web_search",
        "limit": 10,
        "sources": ["toutiao", "douyin", "moji"],
        "user_location": {
            "type": "approximate",
            "country": "中国",
            "region": "浙江",
            "city": "杭州"
        }
    }
])

def handle_chat_tool_call(tool_call) -> str:
    function_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)
    
    print(f"\n[工具调用：{function_name}]")
    print(f"[参数：{arguments}]")
    
    if function_name == "write_text_file":
        result = write_text_file(arguments["file_path"], arguments["content"])
    elif function_name == "read_text_file":
        result = read_text_file(arguments["file_path"])
    elif function_name == "read_working_fold":
        result = read_working_fold()
    else:
        result = f"未知工具：{function_name}"
    
    print(f"[结果：{result}]\n")
    return result

def handle_response_tool_call(tool_call) -> str:
    function_name = tool_call.name
    arguments = tool_call.arguments
    
    if isinstance(arguments, str):
        arguments = json.loads(arguments)
    
    print(f"\n[工具调用：{function_name}]")
    print(f"[参数：{arguments}]")
    
    if function_name == "write_text_file":
        result = write_text_file(arguments["file_path"], arguments["content"])
    elif function_name == "read_text_file":
        result = read_text_file(arguments["file_path"])
    elif function_name == "read_working_fold":
        result = read_working_fold()
    else:
        result = f"未知工具：{function_name}。该工具不存在于本地。"
    
    print(f"[结果：{result}]\n")
    return result
