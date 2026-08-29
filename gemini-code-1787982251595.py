import streamlit as st
import re

st.set_page_config(page_title="독서와 작문 서논술형 자동 채점 시스템", layout="wide")

# --- [1] 핵심 채점 엔진 ---
def check_keywords(answer, required_sets, negative_words):
    """
    answer: 학생 답안
    required_sets: 필수 의미군 리스트의 리스트 (예: [['혼자', '홀로'], ['집중', '몰두']])
    negative_words: 오답 처리할 오개념 키워드 리스트
    """
    # 1. 오개념 및 논리 방향 오류 확인 (금지어 체크)
    for neg in negative_words:
        if re.search(neg, answer):
            return False, f"오개념 또는 지문에 없는 내용 포함됨: '{neg}'"
    
    # 2. 필수 키워드 (의미 허용) 확인
    missing_concepts = []
    for syn_set in required_sets:
        # 동의어 그룹 중 하나라도 포함되어 있으면 통과
        if not any(re.search(syn, answer) for syn in syn_set):
            missing_concepts.append(syn_set[0])
            
    if missing_concepts:
        return False, f"누락된 핵심 개념: {', '.join(missing_concepts)}"
    
    return True, "정답 요건 충족"

def check_explanation_method(answer):
    """설명 방법 명칭(괄호)과 그에 맞는 논리 구조(표현)가 일치하는지 검증"""
    if "(대조)" in answer or "(비교와 대조)" in answer:
        if not re.search(r'(반면|달리|차이|하지만|다르게)', answer):
            return False, "'대조'의 특성이 드러나는 서술어/접속어가 부족합니다."
    elif "(인과)" in answer:
        if not re.search(r'(때문에|므로|라서|따라서|결과)', answer):
            return False, "'인과'의 특성이 드러나는 서술어/접속어가 부족합니다."
    elif "(예시)" in answer:
        if not re.search(r'(예|예를 들어|등이 있다)', answer):
            return False, "'예시'의 특성이 드러나는 표현이 부족합니다."
    else:
        return False, "괄호 안에 적절한 설명 방법 명칭이 없거나 1쪽 이론에 없는 방법입니다."
    return True, "설명 방법 및 논리 구조 적절함"


# --- [2] UI 및 문항별 세부 로직 ---
st.title("📝 서논술형 답안 자동 채점 시스템")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["[1세트] 사회적 촉진/억제", "[2세트] 정전기", "[3세트] 인공 지능 예술"])

# ----------------- [1세트] 사회적 촉진/억제 -----------------
with tab1:
    st.subheader("문항 1: 사회적 촉진과 억제 요약표")
    ans_1_1 = st.text_input("1-(1) 빈칸 입력 (쉬운 과제 특성):", key="1_1")
    ans_1_2 = st.text_input("1-(2) 빈칸 입력 (어려운 과제 환경):", key="1_2")
    ans_1_3 = st.text_input("1-(3) 빈칸 입력 (관련 심리 현상):", key="1_3")
    
    if st.button("1번 문항 채점", key="btn_1"):
        # 1-(1) 채점 로직
        res_1, msg_1 = check_keywords(ans_1_1, [['쉬운', '취미', '노력', '친숙', '좋아하는', '낮은']], ['어려운', '복잡한'])
        # 1-(2) 채점 로직 (혼자 + 집중 의미 필수)
        res_2, msg_2 = check_keywords(ans_1_2, [['혼자', '홀로', '개인'], ['집중', '몰두', '연습', '차분']], ['함께', '모임', '여럿이'])
        # 1-(3) 채점 로직 (정확한 명칭)
        res_3, msg_3 = check_keywords(ans_1_3, [['사회적 억제']], ['촉진', '위축'])
        
        st.info(f"**[채점 결과]**\n* 1-(1): {'✅ 통과' if res_1 else '❌ 오답'} ({msg_1})\n* 1-(2): {'✅ 통과' if res_2 else '❌ 오답'} ({msg_2})\n* 1-(3): {'✅ 통과' if res_3 else '❌ 오답'} ({msg_3})")

    st.subheader("문항 2: 과제 난이도에 따른 학습 전략 (설명문)")
    ans_1_q2 = st.text_area("조건에 맞게 문장 작성 (설명 방법 괄호 표기 포함):", key="1_q2")
    
    if st.button("2번 문항 채점", key="btn_1_q2"):
        # 1. 지문 외 배경지식(백색소음, 스터디카페) 차단 및 2. 설명 방법 논리 체크
        res_k, msg_k = check_keywords(ans_1_q2, [], ['백색소음', '스터디 카페', '스터디카페', '에어팟'])
        res_m, msg_m = check_explanation_method(ans_1_q2)
        
        if res_k and res_m:
            st.success("✅ 통과: 지문 내 정보 활용 및 설명 방법의 논리적 흐름이 확인되었습니다.")
        else:
            st.error(f"❌ 감점 요인 발견:\n- 배경지식 통제: {msg_k}\n- 설명 방법 구조: {msg_m}")
        
        with st.expander("💡 선택지별 모범 답안 보기"):
            st.write("- **(대조):** 쉬운 과제는 여럿이 함께하는 것이 좋지만, 어려운 과제는 혼자 집중해야 한다.")
            st.write("- **(예시):** 친숙한 과목을 공부할 때는 커피숍에서 하거나 공부 모임을 만드는 예가 있다.")
            st.write("- **(인과):** 복잡한 과제는 충분한 연습이 필요하므로 혼자 집중하는 시간을 가져야 한다.")

# ----------------- [2세트] 정전기 -----------------
with tab2:
    st.subheader("문항 1: 정전기 요약표")
    ans_2_1 = st.text_input("1-(1) 빈칸 입력 (물의 비유):", key="2_1")
    ans_2_2 = st.text_input("1-(2) 빈칸 입력 (전하의 상태):", key="2_2")
    ans_2_3 = st.text_input("1-(3) 빈칸 입력 (위험성):", key="2_3")
    
    if st.button("1번 문항 채점", key="btn_2"):
        res_1, msg_1 = check_keywords(ans_2_1, [['고여', '고인']], ['흐르는', '쏟아지는'])
        res_2, msg_2 = check_keywords(ans_2_2, [['이동하지', '머물러', '정지', '가만히']], ['흐름', '이동함'])
        # 결론 방향 확인 (위험하지 않다)
        res_3, msg_3 = check_keywords(ans_2_3, [['위험하지', '피해 없', '안전']], ['감전', '위험함'])
        
        st.info(f"**[채점 결과]**\n* 1-(1): {'✅ 통과' if res_1 else '❌ 오답'} ({msg_1})\n* 1-(2): {'✅ 통과' if res_2 else '❌ 오답'} ({msg_2})\n* 1-(3): {'✅ 통과' if res_3 else '❌ 오답'} ({msg_3})")

# ----------------- [3세트] 인공 지능 예술 -----------------
with tab3:
    st.subheader("문항 2: 인공 지능 그림을 바라보는 시각 (설명문)")
    ans_3_q2 = st.text_area("조건에 맞게 문장 작성 (설명 방법 괄호 표기 포함):", key="3_q2")
    
    if st.button("2번 문항 채점", key="btn_3_q2"):
        # 1. 외부 생성형 AI(미드저니 등) 언급 시 오답 처리 (오개념/배경지식 차단)
        res_k, msg_k = check_keywords(ans_3_q2, [['예술', '인공 지능']], ['미드저니', '달리', '챗GPT', 'DALL-E'])
        res_m, msg_m = check_explanation_method(ans_3_q2)
        
        if res_k and res_m:
            st.success("✅ 통과: 지문 정보 활용 및 설명 방법론 충족")
        else:
            st.error(f"❌ 감점 요인 발견:\n- {msg_k}\n- {msg_m}")
            
        with st.expander("💡 선택지별 모범 답안 보기"):
            st.write("- **(비교와 대조):** 인간의 작품에는 작가의 고유한 경험이 담겨 있지만, 인공 지능의 그림에는 독자적인 철학이 없다는 차이가 있다.")
            st.write("- **(인과):** 인공 지능은 독자적인 철학이나 이야기가 없기 때문에 이를 진정한 예술로 보기는 어렵다.")
            st.write("- **(예시):** 인공 지능 그림의 예로는 1만 5,000점의 초상화를 토대로 그린 에드몽 드 벨라미가 있다.")