# AI Interview Master - 智能模拟面试系统

一个基于大语言模型的 AI 模拟面试系统，可以根据简历和职位信息生成针对性的面试问题，并实时评估回答质量，生成详细的面试报告。

## 功能特性

- **智能简历解析** - 支持 PDF、DOCX、TXT 格式，自动提取姓名、邮箱、电话等关键信息
- **职位信息管理** - 自定义职位要求和职责
- **AI 生成面试题** - 根据简历和职位生成个性化面试问题
- **实时回答评估** - 每题回答后即时评分并给出改进建议
- **综合报告生成** - 面试结束后生成详细的能力评估报告
- **多职位类型支持** - 技术、产品、运营、管理等职位

## 技术栈

- **后端**: Flask + Python
- **数据库**: SQLite
- **AI 能力**: OpenAI GPT-4o (可选，不配置则使用模拟模式)
- **前端**: HTML5 + CSS3 + JavaScript

## 快速启动

```bash
# 1. 进入项目目录
cd ai_interview

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 运行应用
python app.py
```

访问 http://localhost:5000

## 环境变量 (可选)

```bash
# 设置 OpenAI API Key (用于真实的AI面试评估)
export OPENAI_API_KEY=your_api_key_here

# 不设置则使用模拟模式 (适合开发测试)
```

## 使用流程

1. **上传简历** - 支持 PDF、DOCX、TXT 格式
2. **填写职位信息** - 输入职位名称、公司、要求、职责
3. **开始面试** - AI 依次提问，用户输入回答
4. **实时反馈** - 每题回答后 AI 即时评估并给出建议
5. **查看报告** - 面试结束后生成综合评估报告

## 项目结构

```
ai_interview/
├── app.py                    # Flask 主应用
├── config.py                 # 配置文件
├── requirements.txt          # 依赖列表
├── README.md                 # 项目说明
├── services/                 # 服务模块
│   ├── __init__.py
│   ├── resume_parser.py      # 简历解析服务
│   └── interview_agent.py   # AI 面试智能体
├── static/
│   └── uploads/              # 上传文件目录
└── templates/
    └── index.html            # 前端页面
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/upload/resume` | POST | 上传简历 |
| `/api/job-description` | POST | 创建职位信息 |
| `/api/interview/start` | POST | 开始面试 |
| `/api/interview/<id>/question` | GET | 获取当前问题 |
| `/api/interview/<id>/answer` | POST | 提交回答 |
| `/api/interview/<id>/finish` | POST | 结束面试 |
| `/api/interview/<id>/report` | GET | 获取面试报告 |

## 扩展建议

1. 接入语音识别，实现语音问答
2. 添加视频面试功能
3. 增加面试题库管理
4. 添加多语言支持
5. 接入企业招聘系统