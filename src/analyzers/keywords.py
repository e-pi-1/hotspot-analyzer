"""
关键词提取模块
"""
from typing import List, Tuple
import jieba
import jieba.analyse
from loguru import logger


class KeywordExtractor:
    """关键词提取器"""
    
    def __init__(self):
        # 初始化结巴分词
        jieba.setLogLevel("ERROR")
    
    def extract_tfidf(
        self,
        text: str,
        top_k: int = 10,
        allow_pos: Tuple[str, ...] = ('n', 'vn', 'v')
    ) -> List[Tuple[str, float]]:
        """
        使用 TF-IDF 提取关键词
        
        Args:
            text: 文本内容
            top_k: 返回关键词数量
            allow_pos: 允许的词性
            
        Returns:
            [(关键词，权重), ...]
        """
        try:
            keywords = jieba.analyse.extract_tags(
                text,
                topK=top_k,
                withWeight=True,
                allowPOS=allow_pos
            )
            return keywords
        except Exception as e:
            logger.error(f"TF-IDF 关键词提取失败：{e}")
            return []
    
    def extract_textrank(
        self,
        text: str,
        top_k: int = 10,
        allow_pos: Tuple[str, ...] = ('n', 'vn', 'v')
    ) -> List[Tuple[str, float]]:
        """
        使用 TextRank 提取关键词
        
        Args:
            text: 文本内容
            top_k: 返回关键词数量
            allow_pos: 允许的词性
            
        Returns:
            [(关键词，权重), ...]
        """
        try:
            keywords = jieba.analyse.textrank(
                text,
                topK=top_k,
                withWeight=True,
                allowPOS=allow_pos
            )
            return keywords
        except Exception as e:
            logger.error(f"TextRank 关键词提取失败：{e}")
            return []
    
    def extract_batch(
        self,
        texts: List[str],
        method: str = "tfidf",
        top_k: int = 5
    ) -> List[str]:
        """
        批量提取关键词并合并
        
        Args:
            texts: 文本列表
            method: 方法 (tfidf/textrank)
            top_k: 每个文本提取的关键词数
            
        Returns:
            合并后的关键词列表
        """
        all_keywords = {}
        
        for text in texts:
            if method == "tfidf":
                keywords = self.extract_tfidf(text, top_k)
            else:
                keywords = self.extract_textrank(text, top_k)
            
            for kw, weight in keywords:
                if kw in all_keywords:
                    all_keywords[kw] += weight
                else:
                    all_keywords[kw] = weight
        
        # 按权重排序
        sorted_keywords = sorted(
            all_keywords.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [kw for kw, _ in sorted_keywords[:top_k * 3]]
