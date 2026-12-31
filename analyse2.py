
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from analyse import movies
import pandas as pd
import numpy as np
import plotly.express as px

# Streamlit 页面设置
st.set_page_config(page_title="电影聚类分析", layout="wide")

MOVIE_THEME = {
    "深蓝": "#1C2B4A",
    "胶片紫": "#6A5ACD",
    "金色": "#D4AF37",
    "高亮青": "#00CED1"
}

st.markdown(f"""
<div style="text-align: center; padding: 20px; background: linear-gradient(135deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); border-radius: 15px; margin-bottom: 20px;">
    <h1 style="color: {MOVIE_THEME['金色']}; margin: 0;">📊 电影聚类分析 (K=3)</h1>
    <p style="color: white;">识别：冷门神作 vs 大众经典 vs 平庸之作</p>
</div>
""", unsafe_allow_html=True)

# 1. 准备特征数据
feature_cols = ['rating', 'ratingsum', 'year']
X = movies[feature_cols].copy()
X['log_ratingsum'] = np.log1p(X['ratingsum'])
X = X.fillna(X.mean())

# 2. 数据标准化
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X[['rating', 'log_ratingsum', 'year']])

# 3. K-Means 聚类
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
movies['cluster_label'] = kmeans.fit_predict(X_scaled)
movies['log_ratingsum'] = X['log_ratingsum']

# 4. 聚类统计表
cluster_stats = movies.groupby('cluster_label')[['rating', 'ratingsum', 'year']].mean()
cluster_stats['count'] = movies.groupby('cluster_label')['rating'].count()

# 5. 自动识别冷门神作 (评分高，热度低)
target_clusters = cluster_stats[
    (cluster_stats['rating'] > movies['rating'].mean()) &
    (cluster_stats['ratingsum'] < movies['ratingsum'].mean())
].index
target_cluster = target_clusters[0] if len(target_clusters) > 0 else None

col1, col2 = st.columns([2, 1])
with col1:
    # 交互式散点图 (Plotly)
    fig = px.scatter(
        movies, x='log_ratingsum', y='rating', color=movies['cluster_label'].astype(str),
        title='聚类结果分布：评分 vs 热度(Log)',
        labels={'log_ratingsum': 'Log(评分人数)', 'rating': '评分', 'color': '簇 ID'},
        color_discrete_sequence=[MOVIE_THEME['高亮青'], MOVIE_THEME['金色'], MOVIE_THEME['胶片紫']],
        hover_data=['name', 'year'] if 'name' in movies.columns and 'year' in movies.columns else None
    )
    fig.update_layout(height=500, template="plotly_white")
    st.plotly_chart(fig, width='stretch')

with col2:
    st.markdown(f"""
    <div style="background: white; padding: 15px; border-radius: 10px; border-left: 5px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h4 style="color: {MOVIE_THEME['深蓝']};">聚类统计中心</h4>
    </div>
    """, unsafe_allow_html=True)
    st.dataframe(cluster_stats, width='stretch')
    if target_cluster is not None:
        st.info(f"🤖 自动识别：**Cluster {target_cluster}** 具有高分低热特征，判定为 **“冷门神作”**。")
    else:
        st.warning("未能自动识别出 '冷门神作' 簇，请检查数据分布。")

# 6. 保存聚类结果
movies.to_csv('movies_with_clusters.csv', index=False)
st.info("已保存带有聚类结果的数据文件：movies_with_clusters.csv")