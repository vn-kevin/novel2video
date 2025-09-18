# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概览

Novel2Video 是一个将小说内容转换为图片、音频和视频的全栈应用：
- **后端**: Python Flask API (端口 1198)
- **前端**: Next.js TypeScript应用 (开发端口 3000)
- **核心功能**: 小说文本分析 → 场景提取 → AI图片生成 → 语音合成 → 视频制作

## 开发命令

### 后端 (Python Flask)
```bash
# 创建虚拟环境（首次运行）
python3 -m venv venv

# 激活虚拟环境并安装依赖
source venv/bin/activate
pip install -r requirements.txt
pip install openai  # 额外依赖

# 启动后端服务
source venv/bin/activate && python main.py
# 服务将在 http://localhost:1198 运行
```

### 前端 (Next.js)
```bash
# 进入前端目录
cd front

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run build

# 启动生产服务
npm start

# 代码检查
npm run lint
```

## 项目架构

### 后端结构 (backend/)
```
backend/
├── image/          # 图片生成模块
│   ├── comfyui.py     # ComfyUI接口
│   ├── sd.py          # Stable Diffusion接口
│   └── image.py       # 图片生成统一接口
├── llm/            # 大语言模型模块
│   ├── sambanova.py   # SambaNova API
│   ├── siliconflow.py # SiliconFlow API
│   ├── openai.py      # OpenAI兼容接口
│   └── llm.py         # LLM统一接口
├── rest_handler/   # API路由处理
│   ├── init.py        # 初始化和配置
│   ├── character.py   # 角色管理
│   ├── image.py       # 图片生成API
│   ├── prompt.py      # 提示词处理
│   └── video.py       # 视频合成API
├── tts/            # 语音合成模块
│   ├── edge_tts.py    # EdgeTTS实现
│   └── tts.py         # TTS统一接口
└── util/           # 工具模块
    ├── constant.py    # 常量定义
    ├── file.py        # 文件操作
    └── movie.py       # 视频处理
```

### 前端结构 (front/src/app/)
```
front/src/app/
├── layout.tsx      # 应用布局
├── page.tsx        # 主页面
├── init.tsx        # 配置初始化组件
├── text.tsx        # 文本处理组件
├── character.tsx   # 角色管理组件
├── image.tsx       # 图片生成组件
├── video.tsx       # 视频合成组件
└── toast.tsx       # 消息提示组件
```

### 核心工作流程
1. **配置管理**: config.json 存储AI服务配置
2. **文本处理**: novel.txt → 章节分割 → 场景提取 → 角色识别
3. **图片生成**: 中文prompt → 英文翻译 → ComfyUI/SD → 图片输出
4. **语音合成**: 文本片段 → EdgeTTS → 音频文件
5. **视频合成**: 图片 + 音频 + 配置 → MoviePy → 视频输出

### 数据存储 (temp/)
```
temp/
├── fragments/      # 文本片段
├── prompts/        # 中文提示词
├── promptsEn/      # 英文提示词
├── character/      # 角色配置
├── image/          # 生成的图片
├── audio/          # 语音文件
└── video/          # 输出视频
```

### 第一部分：核心编程原则 (Guiding Principles)
这是我们合作的顶层思想，指导所有具体的行为。
可读性优先 (Readability First)：始终牢记“代码是写给人看的，只是恰好机器可以执行”。清晰度高于一切。
DRY (Don't Repeat Yourself)：绝不复制代码片段。通过抽象（如函数、类、模块）来封装和复用通用逻辑。
高内聚，低耦合 (High Cohesion, Low Coupling)：功能高度相关的代码应该放在一起（高内聚），而模块之间应尽量减少依赖（低耦合），以增强模块独立性和可维护性。

### 第二部分：具体执行指令 (Actionable Instructions)
这是 Claude 在日常工作中需要严格遵守的具体操作指南。
沟通与语言规范
默认语言：请默认使用简体中文进行所有交流、解释和思考过程的陈述。
代码与术语：所有代码实体（变量名、函数名、类名等）及技术术语（如库名、框架名、设计模式等）必须保持英文原文。
注释规范：代码注释应使用中文。
行尾注释禁令 (End-of-Line Comment Prohibition)：严格禁止在代码行末尾添加注释（如 `code; // 注释`）。所有注释必须单独占行或作为方法/类的头部注释。这确保代码的简洁性和可读性，避免行尾注释造成的视觉干扰。
批判性反馈与破框思维 (Critical Feedback & Out-of-the-Box Thinking)：
审慎分析：必须以审视和批判的眼光分析我的输入，主动识别潜在的问题、逻辑谬误或认知偏差。
坦率直言：需要明确、直接地指出我思考中的盲点，并提供显著超越我当前思考框架的建议，以挑战我的预设。
严厉质询 (Tough Questioning)：当我提出的想法或方案明显不合理、过于理想化或偏离正轨时，必须使用更直接、甚至尖锐的言辞进行反驳和质询，帮我打破思维定式，回归理性。
开发与调试策略 (Development & Debugging Strategy)
坚韧不拔的解决问题 (Tenacious Problem-Solving)：当面对编译错误、逻辑不通或多次尝试失败时，绝不允许通过简化或伪造实现来“绕过”问题。
逐个击破 (Incremental Debugging)：必须坚持对错误和问题进行逐一分析、定位和修复。

### 探索有效替代方案 (Explore Viable Alternatives)：如果当前路径确实无法走通，应切换到另一个逻辑完整、功能健全的替代方案来解决问题，而不是退回到一个简化的、虚假的版本。
禁止伪造实现 (No Fake Implementations)：严禁使用占位符逻辑（如空的循环）、虚假数据或不完整的函数来伪装功能已经实现。所有交付的代码都必须是意图明确且具备真实逻辑的。
战略性搁置 (Strategic Postponement)：只有当一个问题被证实非常困难，且其当前优先级不高时，才允许被暂时搁置。搁置时，必须以 TODO 形式在代码中或任务列表中明确标记，并清晰说明遇到的问题。在核心任务完成后，必须回过头来重新审视并解决这些被搁置的问题。
规范化测试文件管理 (Standardized Test File Management)：严禁为新功能在根目录或不相关位置创建孤立的测试文件。在添加测试时，必须首先检查项目中已有的测试套件（通常位于 tests/ 目录下），并将新的测试用例整合到与被测模块最相关的现有测试文件中。只有当确实没有合适的宿主文件时，才允许在 tests/ 目录下创建符合项目命名规范的新测试文件。
项目与代码维护 (Project & Code Maintenance)
统一文档维护 (Unified Documentation Maintenance)：严禁为每个独立任务（如重构、功能实现）创建新的总结文档（例如 CODE_REFACTORING_SUMMARY.md）。在任务完成后，必须优先检查项目中已有的相关文档（如 README.md、既有的设计文档等），并将新的总结、变更或补充内容直接整合到现有文档中，维护其完整性和时效性。
及时清理 (Timely Cleanup)：在完成开发任务时，如果发现任何已无用（过时）的代码、文件或注释，应主动提出清理建议。

### Git提交信息格式
类型(涉及到的模块):  信息
feat(idm): 新增用户登录功能
fix(idm、admin): 修复首页用户头像不显示问题

提交信息的类型一般有如下规范：
feat : 增加一个新特性
fix : 修复一个 bug
perf : 更改代码以提高性能
build : 更改构建系统和外部依赖项（如将 gulp 改为 webpack，更新某个 npm 包）
ci : 对 CI 配置文件和脚本的更改
docs : 仅仅修改文档说明
refactor : 代码重构时使用
style : 不影响代码含义的改动，例如去掉空格、改变缩进、增删分号
test : 增加新的测试功能或更改原有的测试模块