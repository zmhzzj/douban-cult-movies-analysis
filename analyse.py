import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from ast import literal_eval  # 用于安全解析字符串列表

# 设置绘图风格
sns.set(style="whitegrid", context="talk")
plt.rcParams['font.sans-serif'] = ['SimHei'] # 解决中文显示问题
plt.rcParams['axes.unicode_minus'] = False

# 1. 加载数据
# 注意：根据你的文件说明，tags列包含引号和方括号，需要特殊处理
movies = pd.read_csv('data/movies.csv')

# 2. 数据清洗与预处理
# 将字符串格式的列表 "['a', 'b']" 转换为真正的 Python list
# 如果数据中有空值需要先填充，防止报错
movies['tags'] = movies['tags'].fillna("[]").apply(lambda x: literal_eval(x) if isinstance(x, str) else [])

# 生成对数变换的评分人数列
movies['log_ratingsum'] = np.log1p(movies['ratingsum']) 

if __name__ == "__main__":
    # 查看基本信息
    print("数据集大小:", movies.shape)
    print("缺失值情况:\n", movies.isnull().sum())
    print("-" * 30)
    print(movies.head(2))

    # 评分人数与评分的关系探索
    plt.figure(figsize=(12, 6))

    # 子图1：原始数据的散点图
    plt.subplot(1, 2, 1)
    sns.scatterplot(x='ratingsum', y='rating', data=movies, alpha=0.3, s=10)
    plt.title('原始分布：评分 vs 评分人数')
    plt.xlabel('评分人数')
    plt.ylabel('评分')

    # 子图2：对数变换后的散点图（核心图表）
    plt.subplot(1, 2, 2)
    sns.scatterplot(x='log_ratingsum', y='rating', data=movies, alpha=0.3, s=10, color='purple')
    plt.title('对数变换后：评分 vs Log(评分人数)')
    plt.xlabel('Log(评分人数)')
    plt.ylabel('评分')

    plt.tight_layout()
    plt.show()

    # 4. 确定切分阈值（用于定义“冷门”和“热门”）
    # 我们看下评分人数的分位数
    print("评分人数分位数统计：")
    print(movies['ratingsum'].describe(percentiles=[0.25, 0.5, 0.75, 0.9, 0.95]))

    # 假设根据上面的统计，我们设定：
    # 高分线 = 8.0
    # 热度线 = 评分人数的中位数（或75分位，具体看上面的describe输出）

    rating_threshold = 8.0
    popularity_threshold = movies['ratingsum'].quantile(0.75) # 假设取前25%为热门

    def classify_movie(row):
        if row['rating'] >= rating_threshold and row['ratingsum'] >= popularity_threshold:
            return '大众经典'
        elif row['rating'] >= rating_threshold and row['ratingsum'] < popularity_threshold:
            return '冷门神作'
        elif row['rating'] < rating_threshold and row['ratingsum'] >= popularity_threshold:
            return '高热争议' # 或商业烂片
        else:
            return '普通电影'

    movies['segment'] = movies.apply(classify_movie, axis=1)

    # 看看各类别数量
    print(movies['segment'].value_counts())

    # 可视化不同群体的分布
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='log_ratingsum', y='rating', hue='segment', data=movies, s=20, palette='Set1')
    plt.axhline(rating_threshold, ls='--', color='grey')
    plt.axvline(np.log1p(popularity_threshold), ls='--', color='grey')
    plt.title('电影分层结构：寻找“冷门神作”')
    plt.show()

    from collections import Counter

    def get_top_tags(segment_name, top_n=15):
        """提取某类电影的高频标签"""
        subset = movies[movies['segment'] == segment_name]
        all_tags = []
        for tags in subset['tags']:
            all_tags.extend(tags)
        return pd.Series(Counter(all_tags)).sort_values(ascending=False).head(top_n)

    # 对比分析
    niche_tags = get_top_tags('冷门神作')
    popular_tags = get_top_tags('大众经典')

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    niche_tags.sort_values().plot(kind='barh', ax=axes[0], color='teal')
    axes[0].set_title('“冷门神作”的高频标签')

    popular_tags.sort_values().plot(kind='barh', ax=axes[1], color='coral')
    axes[1].set_title('“大众经典”的高频标签')

    plt.tight_layout()
    plt.show()