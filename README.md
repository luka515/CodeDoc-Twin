# CodeDoc Twin

轻量代码 - 文档双向同步工具

## 快速开始

### 1. 启动服务端

打开终端 1，运行：

```bash
cd server
python run_server.py
```

服务端会启动两个服务：
- Flask API: http://127.0.0.1:8765
- MkDocs 文档站: http://127.0.0.1:8766

### 2. 启动客户端

打开终端 2，运行：

```bash
cd client
python main.py
```

客户端会监听当前目录下的代码文件变化。

### 3. 测试功能

#### 代码→文档同步

1. 打开 `test_example.py`
2. 修改注释内容
3. 保存文件
4. 访问 http://127.0.0.1:8766/hello-world/ 查看文档是否更新

#### 文档→代码同步

1. 打开 `server/docs/docs/hello-world.md`
2. 修改文档内容
3. 保存文件
4. 等待约 10 秒，查看 `test_example.py` 中的注释是否更新

## 使用说明

### 在代码中添加文档绑定

在代码注释中使用 `@doc: <文档ID>` 标签：

```python
# @doc: my-function-doc
# 这是我的函数文档
# 
# 功能说明：
# - 这是一个示例函数
def my_function():
    pass
```

### 支持的注释格式

- Python: `#` 单行注释
- JavaScript/TypeScript: `//` 单行注释
- Java/C++: `/* */` 多行注释
- Python: `""" """` 或 `''' '''` 多行字符串

### 项目结构

```
codedoc-twin/
├── server/          # 服务端
│   ├── api/         # Flask API
│   ├── data/        # 数据库
│   ├── docs/        # MkDocs 文档
│   └── run_server.py
├── client/          # 客户端
│   ├── parser.py    # 注释解析
│   ├── watcher.py   # 文件监听
│   ├── sync.py      # 同步逻辑
│   └── main.py
└── scripts/         # 启动脚本
```

## 技术栈

- 后端: Flask + SQLite
- 文档站: MkDocs + Material 主题
- 客户端: watchdog + requests

## 注意事项

- 服务端和客户端需要同时运行
- 默认只监听本地（127.0.0.1），不暴露公网
- 冲突时会提示，不会自动覆盖
