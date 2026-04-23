# 大模型 API 调用学习工具

本项目是一个学习项目，通过对比 OpenAI 的 **Chat Completions API** 和 **Responses API**，深入理解大模型 API 调用的核心概念，包括上下文管理、工具调用和响应处理。

## 📁 项目结构

```
d:\python\model_api_learning\
├── chat.py              # Chat Completions API 实现
├── response.py          # Responses API 实现
├── tool.py              # 工具定义和调用处理（共享）
├── requirements.txt     # 依赖包
├── .env.example         # 环境变量配置示例
└── json/                # API 响应保存目录
```

## 🚀 快速开始

### 1. 安装依赖

```powershell
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，并填写你的配置：

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o
```

### 3. 运行程序

**Chat Completions API:**
```powershell
python chat.py
```

**Responses API:**
```powershell
python response.py
```

## 📚 核心学习点

### 1. 上下文管理对比

#### Chat Completions API - 手动维护上下文

```python
# chat.py
messages = []  # 手动维护消息列表

# 添加用户消息
messages.append({"role": "user", "content": user_input})

# 调用 API
response = client.chat.completions.create(
    model=model,
    messages=messages,  # 传递完整的消息历史
    tools=chat_tools
)

# 添加助手响应到上下文
messages.append(message)

# 工具调用后，手动添加工具响应
messages.append({
    "role": "tool",
    "tool_call_id": tool_call.id,
    "content": result
})
```

**特点：**
- ✅ 完全控制上下文内容
- ✅ 可以修改、删除消息
- ❌ 需要手动管理消息列表
- ❌ 每次请求都发送完整上下文（token 消耗大）

#### Responses API - 自动管理上下文

```python
# response.py
previous_response_id = None  # 只保存响应 ID

# 首次调用
response = client.responses.create(
    model=model,
    input=user_input,  # 只需传递当前输入
    tools=response_tools
)

# 后续调用，通过 ID 关联
response = client.responses.create(
    model=model,
    input=user_input,
    tools=response_tools,
    previous_response_id=previous_response_id  # 关键：关联上一轮响应
)

# 工具调用后，创建新响应
tool_response = client.responses.create(
    model=model,
    input=[{
        "type": "function_call_output",
        "call_id": output_item.call_id,
        "output": result
    }],
    previous_response_id=response.id
)

previous_response_id = tool_response.id  # 更新 ID
```

**特点：**
- ✅ 上下文存储在服务器端
- ✅ 只需传递响应 ID
- ✅ 减少网络传输（节省 token）
- ❌ 无法直接修改历史上下文

### 2. 工具调用对比

#### 工具定义格式

**Chat Completions API - 嵌套结构：**
```python
# tool.py
chat_tools = [
    {
        "type": "function",
        "function": {  # 嵌套在 function 字段下
            "name": "write_text_file",
            "description": "...",
            "parameters": {...}
        }
    }
]
```

**Responses API - 扁平结构：**
```python
# tool.py
response_tools = [
    {
        "type": "function",
        "name": "write_text_file",  # 直接在顶层
        "description": "...",
        "parameters": {...}
    },
    {
        "type": "web_search",  # 支持其他工具类型
        "limit": 10,
        "sources": ["toutiao", "douyin"]
    }
]
```

#### 工具调用处理

**Chat Completions API：**
```python
# chat.py
if message.tool_calls:
    messages.append(message)  # 添加工具调用到上下文
    
    for tool_call in message.tool_calls:
        result = handle_chat_tool_call(tool_call)
        
        # 添加工具响应到上下文
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": result
        })
    
    # 再次调用 API 获取后续响应
    follow_up_response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=chat_tools
    )
```

**Responses API：**
```python
# response.py
if output_item.type == "function_call":
    result = handle_response_tool_call(output_item)
    
    # 创建新响应，传递工具输出
    tool_response = client.responses.create(
        model=model,
        input=[{
            "type": "function_call_output",
            "call_id": output_item.call_id,
            "output": result
        }],
        previous_response_id=response.id
    )
    
    previous_response_id = tool_response.id
```

**关键差异：**
| 方面 | Chat Completions | Responses |
|------|-----------------|-----------|
| 工具调用字段 | `message.tool_calls` | `response.output` 中的 `function_call` 项 |
| 工具响应格式 | `{"role": "tool", ...}` | `{"type": "function_call_output", ...}` |
| 后续调用 | 重新发送完整 `messages` | 使用 `previous_response_id` 关联 |

### 3. JSON 响应结构对比

#### Chat Completions API 响应（真实示例）

以下是工具调用时的实际响应（已简化）：

```json
{
  "id": "021776389605359c63a6ac480f44318ff02bbee696f611078a973",
  "object": "chat.completion",
  "model": "doubao-seed-1-8-251228",
  "choices": [
    {
      "finish_reason": "tool_calls",
      "message": {
        "role": "assistant",
        "content": "",
        "tool_calls": [
          {
            "id": "call_m29okcj9isk1zzw6rs5cc8xe",
            "type": "function",
            "function": {
              "name": "write_text_file",
              "arguments": "{\"file_path\": \"王子救公主的童话故事.txt\", \"content\": \"《剑与星光：王子的救赎之旅》...\"}"
            }
          }
        ]
      }
    }
  ],
  "usage": {
    "prompt_tokens": 884,
    "completion_tokens": 2046,
    "total_tokens": 2930,
    "completion_tokens_details": {
      "reasoning_tokens": 1462
    }
  }
}
```

**结构说明：**
- `choices[0].message.tool_calls[]` - 工具调用数组
- 每个工具调用包含 `id`、`type`、`function`（嵌套 `name` 和 `arguments`）
- `finish_reason: "tool_calls"` 表示模型请求调用工具

#### Responses API 响应（真实示例）

```json
{
  "id": "resp_021776915944462a00ca6d3b1016a4ae30453994686a965d1175b",
  "object": "response",
  "model": "doubao-seed-1-8-251228",
  "output": [
    {
      "type": "reasoning",
      "summary": [
        {
          "type": "summary_text",
          "text": "用户问我能看到什么工具..."
        }
      ]
    },
    {
      "type": "message",
      "role": "assistant",
      "content": [
        {
          "type": "output_text",
          "text": "我可以使用以下工具：\n\n1. 文件操作类\n   - write_text_file：将指定文本内容写入...\n   - read_text_file：读取指定路径文件...\n   - read_working_fold：读取当前工作目录...\n\n2. 联网搜索类\n   - web_search：支持多源联网信息查询..."
        }
      ]
    }
  ],
  "tools": [
    {
      "name": "write_text_file",
      "parameters": {
        "type": "object",
        "properties": {
          "file_path": {"type": "string", "description": "要写入的文件路径"}
        }
      }
    }
  ],
  "usage": {
    "input_tokens": 100,
    "output_tokens": 50,
    "total_tokens": 150
  }
}
```

(更详细的工具调用以及响应可查看[询问大模型领域新闻.json](docs/response_002_20260423_114707.json))
**结构说明：**
- `output[]` - 有序的输出数组，可包含多种类型（`reasoning`、`message`、`function_call`）
- `content[]` - 消息内容数组，每个元素有 `type` 和 `text`
- `tools[]` - 使用的工具定义（扁平结构，无 `function` 嵌套）

**关键差异对比表：**

| 字段 | Chat Completions | Responses |
|------|-----------------|-----------|
| 响应对象 | `choices[0].message` | `output[]` 数组 |
| 文本内容 | `message.content`（字符串） | `output[].content[].text`（数组） |
| 工具调用 | `message.tool_calls[]` | `output[]` 中的 `function_call` 项 |
| 推理内容 | `reasoning_content`（部分模型） | `output[]` 中的 `reasoning` 对象 |
| 使用量字段 | `prompt_tokens` / `completion_tokens` | `input_tokens` / `output_tokens` |
| 工具定义位置 | 请求时传递 | 响应中包含 `tools[]` |


## 🛠️ 自定义工具

项目内置了三个工具：

### 1. write_text_file
写入文本到文件
```json
{
  "file_path": "test.txt",
  "content": "Hello, World!"
}
```

### 2. read_text_file
读取文件内容
```json
{
  "file_path": "test.txt"
}
```

### 3. read_working_fold
读取工作目录文件列表（无参数）

### 添加新工具

在 `tool.py` 中：

```python
# 1. 添加工具函数
def new_tool(param1: str) -> str:
    # 实现逻辑
    return f"结果：{param1}"

# 2. 添加到 tool_list
tool_list = [
    # ... 现有工具
    {
        "name": "new_tool",
        "description": "新工具描述",
        "parameters": {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "参数描述"
                }
            },
            "required": ["param1"]
        }
    }
]

# 3. 更新处理函数
def handle_chat_tool_call(tool_call):
    # ...
    elif function_name == "new_tool":
        result = new_tool(arguments["param1"])
```

## 📊 学习建议

1. **对比运行**：同时运行 `chat.py` 和 `response.py`，观察输出差异
2. **查看 JSON**：检查 `json/` 目录下的响应文件，理解数据结构
3. **调试工具调用**：尝试让模型调用工具，观察上下文管理方式
4. **修改代码**：尝试添加新工具，深入理解工具定义格式

## 🔗 相关资源

- [OpenAI Chat Completions API 文档](https://platform.openai.com/docs/api-reference/chat)
- [OpenAI Responses API 文档](https://platform.openai.com/docs/api-reference/responses)
- [Function Calling 指南](https://platform.openai.com/docs/guides/function-calling)

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## ⚠️ 注意事项

- 本项目用于学习目的
- 工具调用可能产生多次 API 请求，注意 token 消耗
- Responses API 的上下文存储在服务器端，注意隐私和安全问题
