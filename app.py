import streamlit as st
import json
import random
import copy

# CSSでボタンスタイル調整（回答ボタンは赤背景・白文字）
st.markdown("""
<style>
    div.stButton > button {
        width: 100%;
        padding: 1rem;
        border-radius: 12px;
        background-color: #fff;
        border: 2px solid transparent;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        cursor: pointer;
        transition: all 0.3s ease;
        font-size: 1rem;
        color: black;
    }
    div.stButton > button:hover {
        background-color: #e3f2fd;
        border-color: #2196f3;
    }
    div.stButton > button:focus {
        outline: none;
        border-color: #0d47a1;
        background-color: #bbdefb;
        font-weight: bold;
        color: black;
    }
    /* 回答ボタン用 */
    div.stButton > button.answer-btn {
        background-color: #e53935 !important;
        color: white !important;
        border-color: #b71c1c !important;
        font-weight: bold;
    }
    div.stButton > button.answer-btn:hover {
        background-color: #b71c1c !important;
        border-color: #7f0000 !important;
        color: white !important;
    }
    div.stButton > button.answer-btn:disabled {
        background-color: #f8bbd0 !important;
        border-color: #f48fb1 !important;
        color: #f48fb1 !important;
        cursor: not-allowed;
    }
</style>
""", unsafe_allow_html=True)

# JSON読み込み
with open("japanese_food_quizzes.json", encoding="utf-8") as f:
    all_quizzes = json.load(f)

def get_quiz_list_with_hard_included(all_quizzes, total=10, hard_count=1):
    # difficultyで分類
    hard_qs = [q for q in all_quizzes if q.get("difficulty", "").lower() == "hard"]
    other_qs = [q for q in all_quizzes if q.get("difficulty", "").lower() != "hard"]

    if len(hard_qs) < hard_count:
        raise ValueError(f"hard問題が{hard_count}問未満です。")

    if len(other_qs) < (total - hard_count):
        raise ValueError(f"normal問題が{total - hard_count}問未満です。")

    selected_hard = random.sample(hard_qs, hard_count)
    selected_others = random.sample(other_qs, total - hard_count)

    quiz_list = selected_hard + selected_others
    random.shuffle(quiz_list)
    return quiz_list

# セッション初期化（hard問題1問必須で10問）
if "quiz_list" not in st.session_state:
    st.session_state.quiz_list = get_quiz_list_with_hard_included(all_quizzes, total=10, hard_count=1)
if "index" not in st.session_state:
    st.session_state.index = 0
if "score" not in st.session_state:
    st.session_state.score = 0
if "hard_correct" not in st.session_state:
    st.session_state.hard_correct = 0
if "answered" not in st.session_state:
    st.session_state.answered = False
if "selected_answer" not in st.session_state:
    st.session_state.selected_answer = None
if "shuffled_options" not in st.session_state:
    st.session_state.shuffled_options = []

# 終了時表示
if st.session_state.index >= 10:
    st.title("🍣 日本の食べ物クイズ 終了！")
    st.write(f"あなたの正解数は **{st.session_state.score} / 10** 問です。")
    st.write(f"難問の正解数は **{st.session_state.hard_correct} 問** です。")
    if st.session_state.hard_correct == 0:
        st.warning("難問はまだまだこれから！頑張って！")
    elif st.session_state.hard_correct <= 3:
        st.info("難問、よく頑張りましたね！")
    else:
        st.success("難問、すごい！かなりの実力です！")

    if st.button("もう一回やる！"):
        st.session_state.quiz_list = get_quiz_list_with_hard_included(all_quizzes, total=10, hard_count=1)
        st.session_state.index = 0
        st.session_state.score = 0
        st.session_state.hard_correct = 0
        st.session_state.answered = False
        st.session_state.selected_answer = None
        st.session_state.shuffled_options = []
        st.rerun()

    st.stop()

quiz = st.session_state.quiz_list[st.session_state.index]

st.title("🍣 日本の食べ物クイズ（10問チャレンジ）")
st.markdown(f"<h4>問題 {st.session_state.index + 1} / 10</h4>", unsafe_allow_html=True)

# 🔴 難問ラベルを表示
if quiz.get("difficulty", "").lower() == "hard":
    st.markdown('<div style="color: red; font-weight: bold; font-size: 20px;">🔴 難問!!</div>', unsafe_allow_html=True)

# 質問表示
st.markdown(f"<div style='background:#f0f4f8;padding:1.5rem;border-radius:15px;margin-bottom:2rem;'><b>{quiz['question']}</b></div>", unsafe_allow_html=True)

# 選択肢をシャッフル（初回のみ）
if not st.session_state.shuffled_options:
    st.session_state.shuffled_options = copy.deepcopy(quiz["options"])
    random.shuffle(st.session_state.shuffled_options)

# 選択肢表示（横並び）
cols = st.columns(len(st.session_state.shuffled_options))
for i, option in enumerate(st.session_state.shuffled_options):
    btn_key = f"opt_{st.session_state.index}_{i}"
    disabled = st.session_state.answered
    if cols[i].button(option, key=btn_key, disabled=disabled):
        st.session_state.selected_answer = option

# 回答するボタン（赤背景）
disabled = (st.session_state.selected_answer is None) or st.session_state.answered
st.markdown("""
<script>
const btns = window.parent.document.querySelectorAll('div.stButton > button');
btns.forEach(btn => {
    if(btn.innerText === "回答する") {
        btn.classList.add("answer-btn");
    }
});
</script>
""", unsafe_allow_html=True)

if st.button("回答する", disabled=disabled):
    st.session_state.answered = True
    if st.session_state.selected_answer == quiz["answer"]:
        st.session_state.score += 1
        if quiz.get("difficulty", "").lower() == "hard":
            st.session_state.hard_correct += 1
    st.rerun()

# 回答後の表示
if st.session_state.answered:
    if st.session_state.selected_answer == quiz["answer"]:
        st.success("正解！🎉")
    else:
        st.error(f"不正解💦 正解は「{quiz['answer']}」です。")

    if st.session_state.index < 9:
        if st.button("次の問題へ"):
            st.session_state.index += 1
            st.session_state.answered = False
            st.session_state.selected_answer = None
            st.session_state.shuffled_options = []
            st.rerun()
    else:
        st.markdown("### 🎉 最後の問題でした！")
        st.markdown("⬇️ 下に結果が表示されます")
        st.session_state.index += 1
        st.rerun()
