import os
from openai import OpenAI
from typing import List, Dict

class AIAnalyzer:
    def __init__(self, deepseek_api_key: str = None):
        """
        初始化 AI 分析器 (目前默认接入 DeepSeek)
        :param deepseek_api_key: DeepSeek API Key
        """
        self.api_key = deepseek_api_key or os.environ.get("DEEPSEEK_API_KEY")
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY 未配置")
        
        # DeepSeek 兼容 OpenAI SDK
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.deepseek.com"
        )
        # 默认使用的模型
        self.model_name = "deepseek-chat"

    def analyze_tweets(self, tweets: List[Dict], analysis_type: str = "综合观点") -> str:
        """
        将推文输入给大模型进行分析
        :param tweets: 推文列表
        :param analysis_type: 想要提取的观点类型 (例如: 宏观分析, 交易观点)
        """
        if not tweets:
            return "没有获取到任何推文，无法进行分析。"

        # 将推文拼接成文本
        tweets_text = ""
        for i, t in enumerate(tweets, 1):
            date_str = t["created_at"].strftime("%Y-%m-%d %H:%M") if t.get("created_at") else "未知时间"
            tweets_text += f"[{i}] {date_str} - {t['text']}\n\n"

        prompt = f"""
你是一个专业的分析师。请根据以下某个用户的推文列表，提取其关于【{analysis_type}】的核心观点。

要求：
1. 结构化输出（使用 Markdown），如：核心观点、具体论据、情绪倾向等。
2. 尽可能客观还原推主的本意。
3. 如果推文中未提及关于【{analysis_type}】的内容，请诚实地说明没有找到相关信息。

推文列表如下：
{tweets_text}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "你是一个严谨客观的金融与数据分析师。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2048
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"AI 分析过程中出现错误: {e}"
