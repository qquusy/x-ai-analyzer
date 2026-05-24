# X (Twitter) 帖子抓取与 AI 总结分析工具 🐦🤖

这是一个基于 Python 和 Streamlit 搭建的轻量级 Web 应用，可以快速抓取指定 X (Twitter) 用户的最新推文，并调用 DeepSeek AI 模型对这些推文进行智能分析总结（如提取宏观分析、交易观点等）。

## ✨ 功能特点

1. **API 自动抓取模式**：
   - 接入官方 X API v2，只需输入目标用户的 Handle（用户名）。
   - 支持公开账号抓取（仅需 Bearer Token）。
   - 支持私密账号抓取（需配置 OAuth 1.0a 的 4 个 User Context Keys 且您的账号已关注对方）。
2. **文本手动粘贴模式 (推荐)**：
   - 如果遇到推特 API 限制（尤其是免费版 Free Tier 的严格限制），可以直接从网页复制推文粘贴进文本框。
   - 无视私密账号和 API 限制，稳定快捷！
3. **DeepSeek AI 强力总结**：
   - 自动清洗和拼接推文数据。
   - 快速提取核心观点、论据和情绪倾向，让冗长的推文流变得一目了然。

## 🚀 快速开始

### 1. 环境准备
确保您的电脑上已安装 Python 3.8+。
将代码克隆到本地后，在项目根目录运行以下命令安装依赖：
```bash
pip install -r requirements.txt
```

### 2. 申请 API Keys
- **X API**：前往 [X Developer Portal](https://developer.x.com/en/portal/dashboard) 申请开发者账号并创建 App，生成所需的 Tokens。
- **DeepSeek API**：前往 [DeepSeek 开放平台](https://platform.deepseek.com/) 申请 API Key。

### 3. 配置密钥
在项目根目录创建 `.env` 文件（或直接复制 `.env.example` 并重命名为 `.env`），填入您的 Keys：

```env
# X (Twitter) 权限配置：抓取私密账号需要这 4 个 Key
X_API_KEY=您的_API_KEY
X_API_SECRET=您的_API_KEY_SECRET
X_ACCESS_TOKEN=您的_ACCESS_TOKEN
X_ACCESS_TOKEN_SECRET=您的_ACCESS_TOKEN_SECRET

# DeepSeek API 配置
DEEPSEEK_API_KEY=您的_DEEPSEEK_KEY

# 如果只查公开账号，填下面这个就行（填了上面 4 个的话这个可以留空）
X_BEARER_TOKEN=
```

### 4. 运行应用
在终端运行以下命令启动 Streamlit 网页：
```bash
python -m streamlit run app.py
```
随后浏览器会自动打开工具界面，开始愉快的抓取和分析吧！

## ⚠️ 注意事项
- 由于推特官方对 Free 免费版 API 进行了大幅限制，可能无法读取除自己以外的 timeline。如果遇到 `403 Forbidden` 或 `401 Unauthorized`，强烈建议在网页中使用【方式二：手动粘贴推文】功能。
- 请勿将 `.env` 文件上传到公开的 GitHub 仓库中，以免泄露您的 API 密钥（本项目已在 `.gitignore` 中配置忽略）。
