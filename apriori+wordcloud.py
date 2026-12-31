import pandas as pd
import streamlit as st
from mlxtend.frequent_patterns import apriori, association_rules
from ast import literal_eval
from sklearn.preprocessing import MultiLabelBinarizer

# 1. 载入数据
@st.cache_data
def load_cluster_data():
    df = pd.read_csv('movies_with_clusters.csv')
    df['tags'] = df['tags'].fillna("[]").apply(literal_eval)
    return df

movies_with_clusters = load_cluster_data()

st.header("🧪 深度关联：解构不同圈子的“创作密码”")
st.write("为了回答“为什么同一拨影人能拍出截然不同的效果”，我们绘制词云，并通过关联规则挖掘两类电影在题材组合上的本质区别。")

# 侧边栏设置：参数调整
st.sidebar.subheader("关联规则参数设置")
target_cluster = st.sidebar.selectbox("选择要分析的电影簇", options=[0, 2], format_func=lambda x: "冷门神作 (Cluster 0)" if x==0 else "大众经典 (Cluster 2)")
min_support = st.sidebar.slider("最小支持度 (出现频率)", 0.01, 0.1, 0.03)
min_lift = st.sidebar.slider("最小提升度 (相关性强度)", 1.2, 5.0, 2.0)

# 2. 数据清洗与过滤（核心改进：去噪 + 同义词合并）

# A. 定义同义词映射表
synonym_map = {
    '动漫': '动画',
    '剧场版': '动画',
    '搞笑': '喜剧',
    '幽默': '喜剧',
    '同性': '同志',
    '惊悚': '恐怖',
    '戏曲': '戏剧'
}

# B. 定义冗余标签
stop_tags = [
    '美国', '中国', '日本', '法国', '英国', '德国', '韩国', '意大利', 
    '电影', '日本动画', '美国电影', '中国电影', '日本电影', '香港电影', '台湾'
]

import matplotlib.pyplot as plt
from wordcloud import WordCloud
import streamlit as st

# ==========================================
# 词云生成函数
# ==========================================
def generate_wordcloud(cluster_id, df, synonym_map, stop_tags):
    # 1. 筛选对应簇的数据
    cluster_data = df[df['cluster_label'] == cluster_id].copy()

    # 2. 处理标签：汇总所有标签
    all_tags = []
    for tags in cluster_data['tags']:
        # 如果你之前已经把 tags 转成了字符串，这里需要 split
        if isinstance(tags, str):
            tag_list = [t.strip() for t in tags.split(',')]
        else:
            tag_list = tags

        # 使用同义词映射并过滤
        clean_list = [synonym_map.get(t, t) for t in tag_list if t not in stop_tags]
        all_tags.extend(clean_list)

    # 将列表转为以空格分隔的字符串
    text = " ".join(all_tags)

    # 3. 配置词云
    # 注意：font_path 需指向你系统中的中文字体文件
    # Windows 通常在 C:/Windows/Fonts/simhei.ttf
    # Mac 通常在 /System/Library/Fonts/STHeiti Light.ttc
    wc = WordCloud(
        font_path='simhei.ttf', # 如果报错，请确保该路径下有字体文件
        background_color='white',
        width=800,
        height=400,
        max_words=100,
        colormap='viridis' if cluster_id == 2 else 'magma' # 大众经典用绿色系，冷门神作用紫色系
    ).generate(text)

    return wc

# ==========================================
# Streamlit 模块展示
# ==========================================
st.divider()
st.subheader("🎨 主题画像：词云视觉对比")
st.write("词云展示了不同圈子电影的“关键词”热度。对比发现，两类电影在题材选择上存在显著的视觉差异。")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🌟 大众经典 (Cluster 2)")
    with st.spinner('生成中...'):
        wc2 = generate_wordcloud(2, movies_with_clusters, synonym_map, stop_tags)
        fig2, ax2 = plt.subplots()
        ax2.imshow(wc2, interpolation='bilinear')
        ax2.axis("off")
        st.pyplot(fig2)
    st.caption("关键词集中在：喜剧、动作、剧情等高普适性题材。")

with col2:
    st.subheader("💎 冷门神作 (Cluster 0)")
    with st.spinner('生成中...'):
        wc0 = generate_wordcloud(0, movies_with_clusters, synonym_map, stop_tags)
        fig0, ax0 = plt.subplots()
        ax0.imshow(wc0, interpolation='bilinear')
        ax0.axis("off")
        st.pyplot(fig0)
    st.caption("关键词集中在：纪录片、人性、社会、深刻等垂直题材。")


def clean_tags(tags):
    # 1. 同义词映射
    standardized_tags = [synonym_map.get(t, t) for t in tags]
    
    # 2. 过滤掉冗余标签并去重（去重很重要，防止映射后出现重复标签）
    result = [t for t in standardized_tags if t not in stop_tags]
    
    return list(set(result))

# 筛选目标数据并应用清洗
analysis_df = movies_with_clusters[movies_with_clusters['cluster_label'] == target_cluster].copy()
analysis_df['filtered_tags'] = analysis_df['tags'].apply(clean_tags)

# 3. 独热编码
mlb = MultiLabelBinarizer()
tag_matrix = mlb.fit_transform(analysis_df['filtered_tags'])
tag_df = pd.DataFrame(tag_matrix, columns=mlb.classes_)

# 将 tag_df转换为布尔类型的 DataFrame，以解决 mlxtend 的性能警告问题
tag_df = tag_df.astype(bool)

# 4. 运行关联规则挖掘
if not tag_df.empty:
    # 寻找频繁项集
    frequent_itemsets = apriori(tag_df, min_support=min_support, use_colnames=True)
    
    if not frequent_itemsets.empty:
        # 生成规则
        rules = association_rules(frequent_itemsets, metric="lift", min_threshold=min_lift)
        
        if not rules.empty:
            # 去除镜像重复（如 {A}->{B} 和 {B}->{A} 只留一个）
            rules['combined'] = rules.apply(lambda x: frozenset(x['antecedents'] | x['consequents']), axis=1)
            rules = rules.drop_duplicates('combined').drop(columns=['combined'])
            
            # 排序展示
            top_rules = rules.sort_values('lift', ascending=False).head(10)

            st.divider()
            st.subheader(f"🎬 {'冷门神作' if target_cluster==0 else '大众经典'} 的核心题材关联")
            st.write(f"在过滤掉地理等冗余信息后，挖掘出该类电影特有的“成功配方”：")
            
            for i, row in top_rules.iterrows():
                ant = list(row['antecedents'])
                con = list(row['consequents'])
                
                # 美化展示
                with st.expander(f"规则：{ant} ➜ {con}"):
                    c1, c2, c3 = st.columns(3)
                    c1.metric("提升度 (Lift)", f"{row['lift']:.2f}")
                    c2.metric("支持度", f"{row['support']:.2%}")
                    c3.metric("置信度", f"{row['confidence']:.2%}")
                    st.write("💡 **洞察：** 这说明当导演选择这几类题材结合时，作品更有可能被打上该类别的印记。")
        else:
            st.warning("提升度设定过高，未找到强关联规则。")
    else:
        st.warning("支持度设定过高，未找到频繁出现的标签组合。")
else:
    st.error("数据处理出错，标签矩阵为空。")

# 5. 结论建议（对应任务说明书 [cite: 18]）
st.divider()
st.info("""
**数据洞察总结：**
- **冷门神作**往往关联着更深层的人文标签（如：人性、社会、犯罪、深刻），这解释了为什么同一拨导演在追求艺术高度时，会刻意避开大众化的“情感公式”。
- **大众经典**的规则通常指向高度类型化的组合（如：动作+科幻），体现了全才影人们在商业化创作时对“工业标准”的精准把控。
""")

