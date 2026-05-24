import tweepy
import os
from typing import List, Dict

class TwitterFetcher:
    def __init__(self, bearer_token: str = None, consumer_key: str = None, consumer_secret: str = None, access_token: str = None, access_token_secret: str = None):
        """
        初始化 Twitter Fetcher
        支持使用 Bearer Token（公开数据）或 OAuth 1.0a（用户授权，可看私密账号）
        """
        # 优先使用 4 个 Key 的用户授权模式（User Context），这样可以抓取您关注的私密账号
        if consumer_key and consumer_secret and access_token and access_token_secret:
            self.client = tweepy.Client(
                consumer_key=consumer_key,
                consumer_secret=consumer_secret,
                access_token=access_token,
                access_token_secret=access_token_secret
            )
            self.use_user_auth = True
        else:
            token = bearer_token or os.environ.get("X_BEARER_TOKEN")
            if not token:
                raise ValueError("未配置 X API 凭证 (需要 Bearer Token 或完整的 4 个 Key)")
            self.client = tweepy.Client(bearer_token=token)
            self.use_user_auth = False

    def get_user_id_by_username(self, username: str) -> str:
        """根据用户名获取 User ID"""
        # 去掉可能存在的 @ 符号
        username = username.lstrip('@')
        response = self.client.get_user(username=username, user_auth=self.use_user_auth)
        if response.data:
            return response.data.id
        else:
            raise ValueError(f"未找到用户: {username}")

    def get_recent_tweets(self, username: str, max_results: int = 10) -> List[Dict]:
        """
        获取指定用户的最新推文
        注意：免费版(Free Tier) 的限制比较多，如果是 Basic Tier 支持更完整的抓取
        """
        user_id = self.get_user_id_by_username(username)
        
        # 获取用户的推文，排除转推和回复，确保都是原创内容
        # 如果需要转推，可以修改 exclude 参数
        response = self.client.get_users_tweets(
            id=user_id,
            max_results=max_results,
            exclude=['retweets', 'replies'],
            tweet_fields=['created_at', 'public_metrics', 'text'],
            user_auth=self.use_user_auth
        )
        
        # 检查是否有权限错误
        if response.errors:
            for error in response.errors:
                if error.get("title") == "Authorization Error" or "Not Authorized" in error.get("detail", ""):
                    raise PermissionError("没有权限获取该用户的推文。该账号可能是私密账号（带锁），且您当前使用的 API 凭证没有关注他。请使用包含 Access Token 的 4 个 Key 进行验证。")

        tweets_data = []
        if response.data:
            for tweet in response.data:
                tweets_data.append({
                    "id": tweet.id,
                    "text": tweet.text,
                    "created_at": tweet.created_at,
                    "metrics": tweet.public_metrics
                })
        return tweets_data
