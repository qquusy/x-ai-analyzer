import streamlit as st
import os
from dotenv import load_dotenv
from twitter_api import TwitterFetcher
from ai_analyzer import AIAnalyzer

# 加载 .env 环境变量
load_dotenv()

st.set_page_config(page_title="X 推文 AI 分析器", layout="wide")

st.title("🐦 X (Twitter) 帖子抓取与 AI 总结工具")
st.markdown("通过输入 X 用户名，快速抓取最近推文并使用 DeepSeek 进行内容总结提取。")

# --- 侧边栏：配置 ---
st.sidebar.header("⚙️ 配置参数")
st.sidebar.markdown("### DeepSeek 配置")
deepseek_api_key = st.sidebar.text_input("DeepSeek API Key", value=os.environ.get("DEEPSEEK_API_KEY", ""), type="password")

st.sidebar.markdown("### X (Twitter) 配置")
st.sidebar.markdown("👉 **提示**：如果是普通公开账号，只填 Bearer Token 即可。如果是**带锁的私密账号**，请留空 Bearer Token，并填写下方的 **4 个 User Context Keys**。")
x_bearer_token = st.sidebar.text_input("X Bearer Token (仅查公开账号)", value=os.environ.get("X_BEARER_TOKEN", ""), type="password")

st.sidebar.markdown("---")
consumer_key = st.sidebar.text_input("API Key (Consumer Key)", value=os.environ.get("X_API_KEY", ""), type="password")
consumer_secret = st.sidebar.text_input("API Key Secret", value=os.environ.get("X_API_SECRET", ""), type="password")
access_token = st.sidebar.text_input("Access Token", value=os.environ.get("X_ACCESS_TOKEN", ""), type="password")
access_token_secret = st.sidebar.text_input("Access Token Secret", value=os.environ.get("X_ACCESS_TOKEN_SECRET", ""), type="password")

st.sidebar.markdown("---")
st.sidebar.markdown("💡 **提示**: \n为了方便，您可以直接在当前目录创建一个 `.env` 文件，将 Key 写在里面，程序会自动读取。")

# --- 主界面：Tabs ---
tab1, tab2 = st.tabs(["📡 方式一：API 自动抓取", "📋 方式二：手动粘贴推文 (推荐)"])

with tab1:
    st.markdown("⚠️ **注意**：推特官方免费版 API（Free Tier）目前**不允许**抓取其他用户的推文（哪怕您关注了他），并且私密账号容易出现 401/403 报错。如果您遇到报错，请使用**方式二**。")
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        username = st.text_input("输入 X 用户名 (例如: elonmusk, 不带@)", value="elonmusk")
    with col2:
        limit = st.number_input("抓取最新推文数量", min_value=1, max_value=100, value=10)
    with col3:
        analysis_type = st.selectbox("提取观点类型", ["综合观点", "宏观分析", "交易观点", "情绪分析"], key="type1")

    if st.button("🚀 开始抓取与分析", type="primary", key="btn1"):
        has_bearer = bool(x_bearer_token)
        has_4keys = bool(consumer_key and consumer_secret and access_token and access_token_secret)
        
        if not (has_bearer or has_4keys):
            st.error("请在侧边栏填入 X Bearer Token，或者完整的 4 个 User Context Keys！")
            st.stop()
        if not deepseek_api_key:
            st.error("请在侧边栏填入 DeepSeek API Key！")
            st.stop()
        
        with st.spinner("正在获取推文数据..."):
            try:
                fetcher = TwitterFetcher(
                    bearer_token=x_bearer_token,
                    consumer_key=consumer_key,
                    consumer_secret=consumer_secret,
                    access_token=access_token,
                    access_token_secret=access_token_secret
                )
                tweets = fetcher.get_recent_tweets(username=username, max_results=limit)
            except Exception as e:
                st.error(f"抓取推文失败: {e}")
                st.stop()

        if not tweets:
            st.warning(f"未抓取到 {username} 的任何近期推文。")
            st.stop()

        st.success(f"成功抓取 {len(tweets)} 条推文！")
        with st.expander("查看原始推文"):
            for i, t in enumerate(tweets, 1):
                st.markdown(f"**[{i}]** {t.get('created_at', '')}")
                st.write(t["text"])
                st.markdown("---")

        with st.spinner("正在使用 DeepSeek 进行 AI 分析..."):
            try:
                analyzer = AIAnalyzer(deepseek_api_key=deepseek_api_key)
                report = analyzer.analyze_tweets(tweets, analysis_type=analysis_type)
            except Exception as e:
                st.error(f"AI 分析失败: {e}")
                st.stop()

        st.subheader("🤖 AI 分析报告")
        st.markdown(report)

with tab2:
    st.markdown("💡 **最稳妥的方案**：直接在网页上复制您想分析的推文内容，粘贴到下方文本框中。此方法**无视私密账号限制、无视 API 额度限制**！")
    manual_analysis_type = st.selectbox("提取观点类型", ["综合观点", "宏观分析", "交易观点", "情绪分析"], key="type2")
    manual_text = st.text_area("在此粘贴推文内容 (直接从网页 Ctrl+C / Ctrl+V 即可)", height=200)
    
    if st.button("🧠 开始分析粘贴的推文", type="primary", key="btn2"):
        if not deepseek_api_key:
            st.error("请在侧边栏填入 DeepSeek API Key！")
            st.stop()
        if not manual_text.strip():
            st.warning("请先粘贴推文内容！")
            st.stop()
            
        with st.spinner("正在使用 DeepSeek 进行 AI 分析..."):
            try:
                # 构造一个模拟的 tweets 列表适配 AIAnalyzer
                pseudo_tweets = [{"created_at": None, "text": manual_text}]
                analyzer = AIAnalyzer(deepseek_api_key=deepseek_api_key)
                report = analyzer.analyze_tweets(pseudo_tweets, analysis_type=manual_analysis_type)
            except Exception as e:
                st.error(f"AI 分析失败: {e}")
                st.stop()

        st.subheader("🤖 AI 分析报告")
        st.markdown(report)

