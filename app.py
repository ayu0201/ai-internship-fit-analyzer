import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="AI Internship Fit Analyzer",
    page_icon="📄",
    layout="centered",
)


def split_words(text: str) -> set[str]:
    if not isinstance(text, str):
        return set()
    return set(text.replace("、", " ").replace(",", " ").split())


def calculate_fit_score(user_skills: str, required_skills: str):
    user_words = split_words(user_skills)
    required_words = split_words(required_skills)

    if not required_words:
        return 0, [], []

    matched = sorted(user_words & required_words)
    missing = sorted(required_words - user_words)
    score = round(len(matched) / len(required_words) * 100)

    return score, matched, missing


def create_mock_ai_result(company, course, score, matched, missing):
    matched_text = "、".join(matched) if matched else "現時点では明確な一致は少ない"
    missing_text = "、".join(missing) if missing else "大きな不足は少ない"

    return f"""
## 相性まとめ

{company} の {course} との相性スコアは **{score}点** です。

## 一致している点

{matched_text}

## 足りない可能性がある点

{missing_text}

## 応募前にやる準備

1. 募集要項から必要スキルをもう一度確認する
2. 自分の経験と近い授業・課題・制作物を整理する
3. GitHubに見せられるREADMEを用意する
4. 不足スキルについて、1日で試した内容をメモする

## 志望動機のたたき台

私は、情報工学で学んだ内容と、AIを活用した開発経験をもとに、実際のビジネス課題に近いテーマに取り組みたいと考えています。

今回、{company} の {course} に興味を持った理由は、必要とされるスキルやテーマが、自分の関心であるAI・データ活用・システム開発と重なるためです。

現時点では {missing_text} について学習余地がありますが、応募準備の中で小さな成果物を作り、理解を深めながら参加したいと考えています。
"""


st.title("AI Internship Fit Analyzer")

st.write(
    "インターン情報と自分のスキルをもとに、相性・不足スキル・応募準備を整理する簡易アプリです。"
)

df = pd.read_csv("internships.csv")

st.subheader("インターン一覧")
st.dataframe(df, width='stretch')

st.subheader("自分のスキル")
user_skills = st.text_area(
    "自分のスキルや経験をスペース区切りで入力",
    value="Python AI API データ分析 Next.js TypeScript GitHub",
    height=120,
)

selected_company = st.selectbox("分析する企業を選択", df["company"].tolist())

target = df[df["company"] == selected_company].iloc[0]

score, matched, missing = calculate_fit_score(user_skills, target["skills"])

st.subheader("相性スコア")
st.metric(label=f"{target['company']} / {target['course']}", value=f"{score} 点")

col1, col2 = st.columns(2)

with col1:
    st.write("### 一致しているスキル")
    if matched:
        for item in matched:
            st.write(f"- {item}")
    else:
        st.write("明確な一致は少ないです。")

with col2:
    st.write("### 足りない可能性があるスキル")
    if missing:
        for item in missing:
            st.write(f"- {item}")
    else:
        st.write("大きな不足は少ないです。")

st.subheader("応募準備メモ")

result = create_mock_ai_result(
    company=target["company"],
    course=target["course"],
    score=score,
    matched=matched,
    missing=missing,
)

st.markdown(result)

st.info(
    "現在はモック出力です。今後、OpenAI API または Gemini API と接続して、より自然な分析文を生成する予定です。"
)

