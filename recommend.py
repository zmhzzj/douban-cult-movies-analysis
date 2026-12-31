import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from ast import literal_eval

# ==========================================
# 1. 数据准备与预处理
# ==========================================
# Fix 1: Convert the 'tags' column to a string to avoid unhashable type errors
@st.cache_data
def load_and_prep_data():
    # 读取数据
    df = pd.read_csv('movies_with_clusters.csv')
    person = pd.read_csv('data/person.csv') # 用于获取导演名字
    relationships = pd.read_csv('data/relationships.csv')

    # 解析 tags
    df['tags'] = df['tags'].fillna("[]").apply(literal_eval)
    df['tags'] = df['tags'].apply(lambda x: ', '.join(x))  # Convert list to string

    # --- 关键步骤：构建“混合特征汤 (Soup)” ---
    # 我们把 标签 + 类型 + 导演 拼成一个长字符串，作为推荐依据

    # 1. 获取每部电影的导演
    # 为了效率，这里简单处理，实际可根据 relationships 表精确匹配
    # 如果没有，我们暂且只用 tags 和 genre，这在大作业中足够了

    # 同义词映射（沿用之前的逻辑）
    synonym_map = {'动漫': '动画', '剧场版': '动画', '搞笑': '喜剧', '幽默': '喜剧'}

    def create_soup(x):
        # 清洗标签
        tags = [synonym_map.get(t, t) for t in x['tags'].split(', ')]
        # 合并 类型 (genre) 和 标签 (tags)
        genre = str(x['genre']).replace('/', ' ') # 将 "剧情/动作" 变成 "剧情 动作"
        return ' '.join(tags) + ' ' + genre + ' ' + str(x['summary'])[:50] # 加入少量简介增加精度

    df['soup'] = df.apply(create_soup, axis=1)

    # 重置索引，确保 index 连续，方便后续查找
    df = df.reset_index(drop=True)
    return df

movies = load_and_prep_data()

# ==========================================
# 2. 训练推荐模型 (TF-IDF)
# ==========================================
@st.cache_resource
def compute_similarity_matrix(df):
    # 使用 TF-IDF 将文本转换为向量
    # min_df=3 过滤掉太罕见的词，stop_words 过滤常见停用词
    tfidf = TfidfVectorizer(stop_words=['电影', '美国', '中国'], min_df=3)
    tfidf_matrix = tfidf.fit_transform(df['soup'])
    
    # 计算余弦相似度矩阵 (速度快，适合 3万条数据)
    cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)
    return cosine_sim

# 计算量较大，Streamlit 会缓存结果，不会每次刷新都卡
with st.spinner('正在启动推荐引擎...'):
    cosine_sim = compute_similarity_matrix(movies)

# 构建反向映射：从电影名查索引
indices = pd.Series(movies.index, index=movies['name']).drop_duplicates()

# ==========================================
# 3. 核心推荐函数
# ==========================================
def get_recommendations(title, cosine_sim=cosine_sim, filter_cluster=None):
    # 1. 找到电影的索引
    try:
        idx = indices[title]
        # 如果有重名电影，取第一个
        if isinstance(idx, pd.Series):
            idx = idx.iloc[0]
    except KeyError:
        return None

    # 2. 获取该电影与所有电影的相似度分数
    sim_scores = list(enumerate(cosine_sim[idx]))

    # 3. 按相似度排序
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # 4. 获取前 30 个候选（排除自己）
    sim_scores = sim_scores[1:31]
    movie_indices = [i[0] for i in sim_scores]
    
    # 5. 获取详细数据
    result = movies.iloc[movie_indices].copy()
    result['similarity'] = [i[1] for i in sim_scores]
    
    # 6. (可选) 过滤特定簇：只看“冷门神作”
    if filter_cluster is not None:
        result = result[result['cluster_label'] == filter_cluster]
    
    return result.head(5) # 只返回前5个

# ==========================================
# 4. Streamlit 界面呈现
# ==========================================
st.divider()
st.header("🔍 遗珠挖掘机：基于内容的相似推荐")

col_search, col_mode = st.columns([3, 1])

with col_search:
    # 搜索框
    selected_movie = st.selectbox(
        "请输入你喜欢的一部电影：",
        options=movies['name'].tolist(),
        # 增加容错：如果找不到霸王别姬，默认选列表第一个
        index=int(movies[movies['name'] == '霸王别姬'].index[0]) if '霸王别姬' in movies['name'].values else 0
    )

with col_mode:
    # 核心功能：模式切换
    rec_mode = st.radio(
        "推荐模式",
        ("寻找同类", "挖掘冷门神作"),
        help="‘寻找同类’推荐相似度最高的电影；‘挖掘冷门神作’会专门从 Cluster 0 中寻找相似电影。"
    )

# 执行推荐
target_cluster = 0 if rec_mode == "挖掘冷门神作" else None
recommendations = get_recommendations(selected_movie, filter_cluster=target_cluster)

if recommendations is not None and not recommendations.empty:
    st.subheader(f"如果你喜欢《{selected_movie}》，那你可能也会喜欢：")
    
    # 使用列布局展示海报
    cols = st.columns(5)
    for i, (_, row) in enumerate(recommendations.iterrows()):
        with cols[i]:
            # ========================================================
            # 核心修改：使用 HTML <img> 标签并添加 referrerpolicy="no-referrer"
            # 这能完美解决豆瓣图片的防盗链问题
            # ========================================================
            img_url = row['img'] if str(row['img']).startswith('http') else "https://via.placeholder.com/300x450?text=No+Image"
            
            st.markdown(
                f"""
                <div style="text-align: center;">
                    <img src="{img_url}" style="width: 100%; border-radius: 5px; box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);" referrerpolicy="no-referrer">
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # 电影名与年份
            st.markdown(f"**{row['name']}** ({row['year']})")
            
            # 评分与簇标签
            cluster_name = "冷门神作" if row['cluster_label'] == 0 else ("大众经典" if row['cluster_label'] == 2 else "普通")
            cluster_color = "purple" if row['cluster_label'] == 0 else "orange"
            
            st.caption(f"⭐ {row['rating']} |[{cluster_name}]")
            
            # 相似度解释条
            st.progress(min(row['similarity'], 1.0), text=f"相似度: {row['similarity']:.1%}")
            
            # 标签处理 (修复之前的 bug)
            # 因为 tags 已经是字符串 "A, B, C"，我们需要先 split 再取前 3 个
            if isinstance(row['tags'], str):
                tag_list = row['tags'].split(', ')
                display_tags = ', '.join(tag_list[:3])
            else:
                display_tags = ""
                
            st.markdown(f"<small style='color:gray'>标签: {display_tags}</small>", unsafe_allow_html=True)

elif recommendations is None:
    st.error("未找到该电影信息。")
else:
    st.warning("在目标类别中未找到足够相似的电影，尝试切换模式？")