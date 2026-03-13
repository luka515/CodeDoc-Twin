# CodeDoc Twin 数据库 Schema

## 表 bindings - 代码-文档绑定关系

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 主键ID |
| doc_id | TEXT | NOT NULL UNIQUE | 文档ID（@doc标签值） |
| file_path | TEXT | NOT NULL | 代码文件绝对路径 |
| start_line | INTEGER | NOT NULL | 注释起始行号 |
| end_line | INTEGER | NOT NULL | 注释结束行号 |
| last_code_sync | DATETIME | NOT NULL | 最后一次代码→文档同步时间 |
| last_doc_sync | DATETIME | NOT NULL | 最后一次文档→代码同步时间 |
| comment_hash | TEXT | NOT NULL | 注释内容哈希值（用于冲突检测） |
| doc_hash | TEXT | NOT NULL | 文档内容哈希值（用于冲突检测） |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 更新时间 |

## 索引
- idx_doc_id: UNIQUE INDEX ON bindings(doc_id)
- idx_file_path: INDEX ON bindings(file_path)
