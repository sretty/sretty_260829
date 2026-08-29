import streamlit as st
import re

# 페이지 설정 및 디자인 CSS 적용 (회색 상자 등 스타일링)
st.set_page_config(page_title="독서와 작문 서논술형 자동 채점 시스템", layout="wide")

st.markdown("""
<style>
    .condition-box {
        background-color: #f1f3f5;
        border-left: 4px solid #adb5bd;
        padding: 12px 16px;
        border-radius: 4px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# --- [1] 핵심 채점 엔진 ---
def check_keywords(answer, required_sets, negative_words):
    for neg in negative_words:
        if re.search(neg, answer):
            return False, f"오개념 또는 지문에 없는 내용 포함됨: '{neg}'"
    
    missing_concepts = []
    for syn_set in required_sets:
        if not any(re.search(syn, answer) for syn in syn_set):
            missing_concepts.append(syn_set[0])
            
    if missing_concepts:
        return False, f"누락된 핵심 개념: {', '.join(missing_concepts)}"
    
    return True, "정답 요건 충족"

def check_explanation_method(answer):
    if "(대조)" in answer or "(비교와 대조)" in answer:
        if not re.search(r'(반면|달리|차이|하지만|다르게)', answer):
            return False, "대조의 특성이 드러나는 서술어나 접속어가 부족합니다."
    elif "(인과)" in answer:
        if not re.search(r'(때문에|므로|라서|따라서|결과)', answer):
            return False, "인과의 특성이 드러나는 서술어이나 접속어가 부족합니다."
    elif "(예시)" in answer:
        if not re.search(r'(예|예를 들어|등이 있다)', answer):
            return False, "예시의 특성이 드러나는 표현이 부족합니다."
    else:
        return False, "괄호 안에 적절한 설명 방법 명칭이 없거나 1쪽 이론에 없는 방법입니다."
    return True, "설명 방법 및 논리 구조 적절함"

# --- [2] UI 및 문항별 세부 로직 ---
st.title("서논술형 답안 자동 채점 시스템")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["[1세트] 사회적 촉진/억제", "[2세트] 정전기", "[3세트] 인공 지능 예술"])

# ----------------- [1세트] 사회적 촉진/억제 -----------------
with tab1:
    st.subheader("실전 적용 1: 학습 환경과 심리 현상")
    
    # 자료 (파란 상자)
    st.info("""
[지문 내용 발췌]
기자: 심리학 용어인 '사회적 촉진'과 '사회적 억제'를 일상생활, 특히 우리의 학습에 어떻게 적용할 수 있을까요?
전문가: 비교적 쉬운 취미 생활이나 큰 노력을 들일 필요가 없는 과제를 할 때는 집에서 혼자 하는 것보다는 커피숍이나 도서관에서 하는 것이 더 효율적일 수 있습니다. 평소 친숙하고 좋아하는 과목이라면 공부 모임을 만들어서 다른 사람들과 함께 공부하는 것도 좋은 방법이죠. 반면, 지나치게 어렵거나 도전이 필요한 과제는 충분히 연습하며 익숙해질 때까지 차분하게 혼자 집중하는 시간을 가지는 것이 좋습니다.
    """)
    
    # 문제 발문 (바탕 텍스트)
    st.markdown("윗글을 요약하여 표로 정리하였다. 빈칸에 들어갈 내용을 찾아 쓰시오.")
    
    ans_1_1 = st.text_input("1번 문항 답안 입력 (쉬운 과제 효율적 환경):", key="1_1")
    ans_1_2 = st.text_input("2번 문항 답안 입력 (어려운 과제 효율적 환경):", key="1_2")
    ans_1_3 = st.text_input("3번 문항 답안 입력 (관련 심리 현상):", key="1_3")
    
    if st.button("1세트 표 문항 채점", key="btn_1"):
        res_1, msg_1 = check_keywords(ans_1_1, [['쉬운', '취미', '노력', '친숙', '좋아하는', '낮은']], ['어려운', '복잡한'])
        res_2, msg_2 = check_keywords(ans_1_2, [['혼자', '홀로', '개인'], ['집중', '몰두', '연습', '차분']], ['함께', '모임', '여럿이'])
        res_3, msg_3 = check_keywords(ans_1_3, [['사회적 억제']], ['촉진', '위축'])
        
        st.info(f"[채점 결과]\n\n 1번 항목: {'통과' if res_1 else '오답'} ({msg_1})\n 2번 항목: {'통과' if res_2 else '오답'} ({msg_2})\n 3번 항목: {'통과' if res_3 else '오답'} ({msg_3})")

    st.markdown("---")
    st.subheader("서술형 2: 과제 난이도에 따른 학습 전략 설명문 작성")
    
    st.markdown("윗글을 활용하여 '과제 난이도에 따른 효율적인 학습 전략'에 대한 설명문을 작성하려 한다. 주어진 첫 문장에 이어지는 내용을 작성하시오.")
    
    # 조건 (회색 박스 + 이모지)
    st.markdown("""
    <div class="condition-box">
    <b>[작성 조건]</b><br>
    📌 서로 다른 2가지의 설명 방법을 사용하여, 주어진 문장에 이어지는 문장을 (1), (2)에 각각 하나씩 작성할 것.<br>
    ⚠️ 윗글에 제시된 내용만을 활용할 것. (외부 배경지식 활용 시 오답 처리)<br>
    📌 각 문장의 끝에 자신이 사용한 설명 방법의 명칭을 괄호에 넣어 표기할 것.
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("제시문: 과제의 특성과 난이도에 따라 우리의 학습 효율을 높이는 방법은 다르게 적용되어야 한다.")
    ans_1_q2 = st.text_area("답안을 입력하세요:", key="1_q2", height=120)
    
    if st.button("2번 설명문 문항 채점", key="btn_1_q2"):
        res_k, msg_k = check_keywords(ans_1_q2, [], ['백색소음', '스터디 카페', '스터디카페', '에어팟'])
        res_m, msg_m = check_explanation_method(ans_1_q2)
        
        if res_k and res_m:
            st.success("통과: 지문 내 정보 활용 및 설명 방법의 논리적 흐름이 확인되었습니다.")
        else:
            st.error(f"감점 요인 발견:\n- 배경지식 통제: {msg_k}\n- 설명 방법 구조: {msg_m}")
        
        with st.expander("선택지별 모범 답안 보기"):
            st.write("- (대조): 쉬운 과제는 여럿이 함께하는 것이 좋지만, 어려운 과제는 혼자 집중해야 한다.")
            st.write("- (예시): 친숙한 과목을 공부할 때는 커피숍에서 하거나 공부 모임을 만드는 예가 있다.")
            st.write("- (인과): 복잡한 과제는 충분한 연습이 필요하므로 혼자 집중하는 시간을 가져야 한다.")

# ----------------- [2세트] 정전기 -----------------
with tab2:
    st.subheader("실전 적용 2: 정전기의 특징과 비유")
    
    st.info("""
[지문 내용 발췌]
기자: 겨울철 불청객인 '정전기'란 정확히 무엇인지 설명 부탁드립니다.
전문가: 정전기는 흐르지 않고 머물러 있는 전기를 말합니다. 실생활에서 쓰는 전기가 '흐르는 물'이라면, 정전기는 '높은 곳에 고여 있는 물'이라고 할 수 있습니다. 정전기의 전압은 매우 높지만, 전하가 이동하지 않고 머물러 있어 위험하지는 않습니다.
    """)
    
    st.markdown("윗글을 요약하여 표로 정리하였다. 빈칸에 들어갈 내용을 찾아 쓰시오.")
    
    ans_2_1 = st.text_input("1번 문항 답안 입력 (물의 비유):", key="2_1")
    ans_2_2 = st.text_input("2번 문항 답안 입력 (전하의 상태):", key="2_2")
    ans_2_3 = st.text_input("3번 문항 답안 입력 (위험성 여부):", key="2_3")
    
    if st.button("2세트 표 문항 채점", key="btn_2"):
        res_1, msg_1 = check_keywords(ans_2_1, [['고여', '고인']], ['흐르는', '쏟아지는'])
        res_2, msg_2 = check_keywords(ans_2_2, [['이동하지', '머물러', '정지', '가만히']], ['흐름', '이동함'])
        res_3, msg_3 = check_keywords(ans_2_3, [['위험하지', '피해 없', '안전']], ['감전', '위험함'])
        
        st.info(f"[채점 결과]\n\n 1번 항목: {'통과' if res_1 else '오답'} ({msg_1})\n 2번 항목: {'통과' if res_2 else '오답'} ({msg_2})\n 3번 항목: {'통과' if res_3 else '오답'} ({msg_3})")

# ----------------- [3세트] 인공 지능 예술 -----------------
with tab3:
    st.subheader("실전 적용 3: 인공 지능이 그린 그림을 바라보는 시각")
    
    st.info("""
[지문 내용 발췌]
전문가: 인간의 작품에는 작가의 고유한 감정이나 철학, 삶의 경험 같은 내외부적인 요소가 종합적으로 담겨 있으므로 예술로 볼 수 있습니다. 하지만 인공 지능은 감정도 느끼지 못하고 독자적인 철학이나 이야기가 없기 때문에 이를 예술로 보기는 어렵습니다. 다만, 기존 미술계에 큰 변화를 가져왔고 예술의 범주를 확장할 수 있다는 점에서 상징적인 가치를 지닙니다.
    """)
    
    st.markdown("인공 지능이 그린 그림에 대한 설명문을 작성하려 한다.")
    
    st.markdown("""
    <div class="condition-box">
    <b>[작성 조건]</b><br>
    📌 서로 다른 설명 방법이 1가지 이상 활용되어야 하며, 각 문장 끝에 명칭을 괄호에 기재할 것.<br>
    ⚠️ 윗글에 제시된 내용만을 활용할 것. (외부 생성형 AI 프로그램 사례 언급 금지)<br>
    📌 (1과 (2)가 논리적 흐름을 갖출 것.
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("제시문: 인공 지능이 그린 그림이 늘어나는 요즘, 우리는 이 작품들을 어떤 눈으로 바라봐야 할지 올바르게 생각해야 한다.")
    ans_3_q2 = st.text_area("답안을 입력하세요:", key="3_q2", height=120)
    
    if st.button("3세트 설명문 문항 채점", key="btn_3_q2"):
        res_k, msg_k = check_keywords(ans_3_q2, [['예술', '인공 지능']], ['미드저니', '달리', '챗GPT', 'DALL-E'])
        res_m, msg_m = check_explanation_method(ans_3_q2)
        
        if res_k and res_m:
            st.success("통과: 지문 정보 활용 및 설명 방법론이 충족되었습니다.")
        else:
            st.error(f"감점 요인 발견:\n- {msg_k}\n- {msg_m}")
            
        with st.expander("선택지별 모범 답안 보기"):
            st.write("- (비교와 대조): 인간의 작품에는 작가의 고유한 경험이 담겨 있지만, 인공 지능의 그림에는 독자적인 철학이 없다는 차이가 있다.")
            st.write("- (인과): 인공 지능은 독자적인 철학이나 이야기가 없기 때문에 이를 진정한 예술로 보기는 어렵다.")
            st.write("- (예시): 인공 지능 그림의 예로는 1만 5,000점의 초상화를 토대로 그린 에드몽 드 벨라미가 있다.")
