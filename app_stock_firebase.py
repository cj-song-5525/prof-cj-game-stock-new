import streamlit as st
import pandas as pd
import random
import re
import json
import firebase_admin
from firebase_admin import credentials, db

# 1. 앱 페이지 설정
st.set_page_config(page_title="SMU Global Economics Stock Game", layout="wide")

st.markdown("""
    <h2 style='font-size: 24px; font-weight: bold; margin-bottom: 0px;'>smu 글로벌경제학과</h2>
    <h1 style='font-size: 32px; font-weight: bold; margin-top: 0px;'>실전 주식투자 게임 (서버 최적화 버전)</h1>
    """, unsafe_allow_html=True)

# 2. Firebase 초기화 및 연동 (중복 초기화 방지)
if not firebase_admin._apps:
    try:
        cred_dict = json.loads(st.secrets["firebase"]["service_account"])
        cred = credentials.Certificate(cred_dict)
        firebase_admin.initialize_app(cred, {
            'databaseURL': st.secrets["firebase"]["databaseURL"]
        })
    except Exception as e:
        st.error(f"Firebase 초기화 실패. Secrets 설정을 확인하세요: {e}")
        st.stop()

# Firebase DB 루트 참조 객체 생성
root_ref = db.reference('/')

# 초기 주식 데이터 세팅 함수
def get_initial_stocks():
    return [
        {"섹터": "IT/반도체", "종목명": "하이퍼반도체", "현재가": 125000, "설명": "글로벌 AI 및 메모리 칩 제조사"},
        {"섹터": "IT/반도체", "종목명": "넥스트AI", "현재가": 85000, "설명": "생성형 AI 알고리즘 개발사"},
        {"섹터": "IT/반도체", "종목명": "클라우드링크", "현재가": 42000, "설명": "기업용 클라우드 인프라 제공"},
        {"섹터": "바이오", "종목명": "제노메디컬", "현재가": 68000, "설명": "유전자 표적 치료제 전문"},
        {"섹터": "바이오", "종목명": "유니버설백신", "현재가": 55000, "설명": "차세대 mRNA 감염병 백신"},
        {"섹터": "바이오", "종목명": "메디봇테크", "현재가": 92000, "설명": "정밀 수술용 의료기기 로봇"},
        {"섹터": "엔터테인먼트", "종목명": "스타더스트엔터", "현재가": 75000, "설명": "글로벌 K-Pop 아티스트 기획사"},
        {"섹터": "엔터테인먼트", "종목명": "글로벌시네마", "현재가": 48000, "설명": "OTT 영상 및 글로벌 콘텐츠 제작"},
        {"섹터": "엔터테인먼트", "종목명": "메타플레이", "현재가": 38000, "설명": "VR 게임 플랫폼 및 메타버스"},
        {"섹터": "2차전지/친환경", "종목명": "코어배터리", "현재가": 155000, "설명": "전기차용 하이니켈 배터리 셀"},
        {"섹터": "2차전지/친환경", "종목명": "리튬이온스", "현재가": 82000, "설명": "배터리 양극재 등 핵심 소재"},
        {"섹터": "2차전지/친환경", "종목명": "그린솔라", "현재가": 28000, "설명": "태양광 모듈 및 신재생 에너지"},
        {"섹터": "금융", "종목명": "대한금융지주", "현재가": 52000, "설명": "국내 최대 시중 은행 및 지주사"},
        {"섹터": "금융", "종목명": "퍼스트보험", "현재가": 35000, "설명": "생명 및 손해보험 복합 금융사"},
        {"섹터": "금융", "종목명": "글로벌에셋관리", "현재가": 64000, "설명": "증권 및 글로벌 자산운용"},
        {"섹터": "플랫폼/서비스", "종목명": "로켓딜리버리", "현재가": 45000, "설명": "전국망 이커머스 및 물류 플랫폼"},
        {"섹터": "플랫폼/서비스", "종목명": "시티라이프서비스", "현재가": 41000, "설명": "O2O 생활 밀착형 모바일 플랫폼"},
        {"섹터": "플랫폼/서비스", "종목명": "트래블조이", "현재가": 33000, "설명": "글로벌 항공권 및 여행 예약"},
        {"섹터": "필수소비재/식품", "종목명": "K-푸드홀딩스", "현재가": 26000, "설명": "K-푸드 글로벌 가공식품 수출"},
        {"섹터": "필수소비재/식품", "종목명": "자연그대로식품", "현재가": 18000, "설명": "친환경 유기농 신선 식자재 유통"},
        {"섹터": "필수소비재/식품", "종목명": "카페베이커리", "현재가": 15000, "설명": "국내 1위 프랜차이즈 F&B"},
        {"섹터": "건설/부동산", "종목명": "메가건설", "현재가": 54000, "설명": "대형 인프라 및 해외 플랜트 건설"},
        {"섹터": "건설/부동산", "종목명": "프리미엄자이", "현재가": 31000, "설명": "국내 고급 주택 및 아파트 시공"},
        {"섹터": "건설/부동산", "종목명": "리츠에스테이트", "현재가": 22000, "설명": "상업용 부동산 임대 및 관리(REITs)"},
        {"섹터": "우주항공/방산", "종목명": "K-디펜스에어로", "현재가": 88000, "설명": "전투기 및 첨단 무기체계 수출"},
        {"섹터": "우주항공/방산", "종목명": "스페이스위저드", "현재가": 45000, "설명": "저궤도 통신 위성 및 발사체"},
        {"섹터": "우주항공/방산", "종목명": "밀리터리테크", "현재가": 29000, "설명": "방산용 레이더 및 정밀 통신 장비"},
        {"섹터": "원자재/에너지", "종목명": "글로벌마이닝", "현재가": 37000, "설명": "구리, 희토류 등 산업용 금속 채굴"},
        {"섹터": "원자재/에너지", "종목명": "오일앤가스", "현재가": 61000, "설명": "전통 원유 정제 및 천연가스 유통"},
        {"섹터": "원자재/에너지", "종목명": "스틸머티리얼", "현재가": 43000, "설명": "고강도 철강재 제조 및 조선용 후판"}
    ]

scenarios_list = [
    {"news": "📉 [거시] 끈적한 물가(Sticky Inflation) 고착화 우려... 연내 금리 인하 기대감 일축", "up": ["금융"], "down": ["건설/부동산", "IT/반도체", "플랫폼/서비스"]},
    {"news": "⚠️ [거시] 글로벌 경기 침체 가시화 및 실업률 급등... '스태그플레이션' 진입 공포", "up": ["필수소비재/식품"], "down": ["건설/부동산", "엔터테인먼트", "우주항공/방산", "플랫폼/서비스"]},
    {"news": "💵 [환율] 원/달러 환율 1,400원 돌파 (초강달러 현상 지속)", "up": ["우주항공/방산", "IT/반도체"], "down": ["필수소비재/식품", "건설/부동산"]},
    {"news": "🕊️ [통화] 물가 안정세 진입 확인... 중앙은행, 선제적 '빅컷(0.5%p 인하)' 단행", "up": ["건설/부동산", "바이오", "플랫폼/서비스"], "down": ["금융"]},
    {"news": "📊 [지표] 예상을 뛰어넘는 소비재 판매 지표 호조... 내수 경기 연착륙 청신호", "up": ["플랫폼/서비스", "필수소비재/식품"], "down": []},
    {"news": "⚔️ [국제] 중동 지역 전면전 발발 위기 고조... 호르무즈 해협 봉쇄 가능성", "up": ["원자재/에너지", "우주항공/방산"], "down": ["플랫폼/서비스", "2차전지/친환경"]},
    {"news": "🛢️ [자원] OPEC+ 기습적인 대규모 원유 감산 합의... 국제 유가 배럴당 100달러 돌파", "up": ["원자재/에너지"], "down": ["플랫폼/서비스", "건설/부동산"]},
    {"news": "⛏️ [자원] 주요 자원국, 구리 및 희토류 등 첨단 산업 필수 광물 '수출 통제' 발표", "up": ["원자재/에너지"], "down": ["IT/반도체", "2차전지/친환경"]},
    {"news": "🤝 [국제] 극단적 무역 분쟁 타결 및 관세 철폐 합의... 글로벌 교역 정상화 훈풍", "up": ["IT/반도체", "플랫폼/서비스"], "down": []},
    {"news": "🤖 [IT] 글로벌 빅테크, AI 수익화 모델 부재 논란... 'AI 인프라 과잉 투자' 회의론 확산", "up": ["금융", "필수소비재/식품"], "down": ["IT/반도체", "플랫폼/서비스"]},
    {"news": "⚡ [IT] 전 세계적인 전력망 부족 사태 발생... 데이터센터 신규 건설 전면 중단 위기", "up": ["원자재/에너지"], "down": ["IT/반도체", "건설/부동산"]},
    {"news": "📱 [IT] 온디바이스 AI(스마트폰 탑재 AI) 대중화 성공... 소비자 교체 주기 폭발적 단축", "up": ["IT/반도체", "플랫폼/서비스"], "down": []},
    {"news": "🚗 [산업] 글로벌 전기차 수요 둔화(Chasm) 장기화... 주요 완성차 업체, 재고 급증 경고", "up": ["원자재/에너지"], "down": ["2차전지/친환경"]},
    {"news": "🔋 [기술] 차세대 전고체 배터리 상용화 기술 세계 최초 확보... K-배터리 글로벌 독점 기대", "up": ["2차전지/친환경"], "down": ["원자재/에너지"]},
    {"news": "🌿 [ESG] 주요 선진국, 내연기관차 퇴출 시한 5년 유예 결정 (환경 규제 완화)", "up": ["원자재/에너지", "건설/부동산"], "down": ["2차전지/친환경"]},
    {"news": "🚨 [블랙] 블랙 먼데이 발발! 글로벌 금융 시스템 연쇄 붕괴 우려로 전 세계 증시 패닉 셀링", "up": [], "down": ["IT/반도체", "바이오", "엔터테인먼트", "2차전지/친환경", "금융", "플랫폼/서비스", "필수소비재/식품", "건설/부동산", "우주항공/방산", "원자재/에너지"]},
    {"news": "🏦 [금융] 가계부채 폭증에 따른 정부의 초강도 대출 규제 및 예대마진 상한제 도입", "up": [], "down": ["금융", "건설/부동산"]},
    {"news": "🏗️ [정책] 정부, 수도권 외곽 100만 호 규모 3기 신도시 조기 착공 및 인프라 투자 발표", "up": ["건설/부동산", "금융"], "down": []},
    {"news": "💊 [바이오] 글로벌 파마의 초대형 임상 3상 실패 소식... K-바이오 섹터 동반 투자심리 악화", "up": [], "down": ["바이오"]},
    {"news": "🧬 [바이오] K-의료 AI 및 정밀 수술 로봇, 美 FDA 전격 승인 및 미국 병원 공급 계약 체결", "up": ["바이오", "IT/반도체"], "down": []},
    {"news": "🎬 [엔터] K-콘텐츠, 글로벌 OTT 최대 시청률 갱신. 단, 제작비 폭등으로 마진율은 급감", "up": [], "down": ["엔터테인먼트"]},
    {"news": "🎫 [엔터] 생성형 AI를 활용한 시각특수효과(VFX) 및 음악 제작 상용화... 엔터사 제작비용 획기적 절감", "up": ["엔터테인먼트"], "down": []},
    {"news": "✈️ [사회] 글로벌 팬데믹 이후 최악의 전염병 재유행 조짐... 국가 간 이동 제한 검토", "up": ["바이오"], "down": ["플랫폼/서비스", "엔터테인먼트", "우주항공/방산"]},
    {"news": "🚀 [방산] 유럽 및 중동 연합국, K-방산 무기 체계 50조 원 규모 초대형 수주 계약 체결", "up": ["우주항공/방산"], "down": []},
    {"news": "🛰️ [우주] 6G 저궤도 통신망 글로벌 표준화 성공... 위성 통신 인프라 대규모 투자 본격화", "up": ["우주항공/방산", "IT/반도체"], "down": []}
]

# 3. 데이터 동기화 최적화 함수 (Firebase 연동)
def get_firebase_data():
    snapshot = root_ref.get()
    if snapshot is None:
        initial_setup = {
            "round": 0,
            "news": "환영합니다! 곧 1라운드 경제 뉴스가 발표됩니다.",
            "is_ended": False,
            "phase": "대기",
            "upcoming_scenario": "",
            "used_scenarios": [],
            "players": {},
            "stocks": get_initial_stocks(),
            "sidecar_active": False
        }
        root_ref.set(initial_setup)
        return initial_setup
    
    # 일부 빈 노드 안정화 처리
    if "players" not in snapshot: snapshot["players"] = {}
    if "used_scenarios" not in snapshot: snapshot["used_scenarios"] = []
    return snapshot

shared_data = get_firebase_data()

# 4. 로그인 (이름 입력) 화면
if 'player_name' not in st.session_state:
    st.info("⚠️ 주의: 게임에 참여할 이름(또는 닉네임)을 **한글/영문 7자 이내**로 입력하세요. (띄어쓰기, 숫자 불가)")
    input_name = st.text_input("이름/닉네임 입력", max_chars=7)
    
    if st.button("게임 입장하기"):
        if not input_name:
            st.warning("이름을 입력해주세요.")
        elif not re.match(r'^[가-힣a-zA-Z]+$', input_name):
            st.error("❌ 규칙 위반! 한글 또는 영문으로만 입력하세요.")
        else:
            st.session_state.player_name = input_name
            # 신규 플레이어 등록 시 해당 유저의 경로에만 최소 단위로 DB Write
            if input_name not in shared_data["players"]:
                db.reference(f'/players/{input_name}').set({"cash": 1000000, "portfolio": {}})
            st.rerun()
    st.stop()

player = st.session_state.player_name

# 유저 데이터 실시간 매핑 최적화
p_data = shared_data["players"].get(player, {"cash": 1000000, "portfolio": {}})
if "portfolio" not in p_data: p_data["portfolio"] = {}

# 5. 자산 계산 로직
def calculate_assets():
    stock_value = 0
    for name, qty in p_data.get("portfolio", {}).items():
        price = next((s['현재가'] for s in shared_data["stocks"] if s['종목명'] == name), 0)
        stock_value += price * qty
    total = p_data.get("cash", 1000000) + stock_value
    return stock_value, total

stock_value, total_assets = calculate_assets()

# 6. 관리자 패널
with st.sidebar:
    st.header("👑 관리자 패널")
    pw = st.text_input("관리자 암호", type="password")
    if pw == "41994978":
        st.success("인증 성공")
        
        # 📊 [추가 기능] 학생 자산 현황 구글시트 변환용 CSV 추출 버튼
        st.subheader("📥 학술 연구용 데이터 추출")
        if shared_data.get("players"):
            export_records = []
            for p_name, p_info in shared_data["players"].items():
                p_portfolio = p_info.get("portfolio", {})
                portfolio_str = ", ".join([f"{k}({v}주)" for k, v in p_portfolio.items() if v > 0])
                
                p_sv = sum(next((s['현재가'] for s in shared_data["stocks"] if s['종목명'] == n), 0) * q for n, q in p_portfolio.items())
                p_total = p_info.get("cash", 1000000) + p_sv
                
                export_records.append({
                    "라운드": shared_data["round"],
                    "학생이름": p_name,
                    "총자산(원)": p_total,
                    "현금잔고(원)": p_info.get("cash", 1000000),
                    "주식가치(원)": p_sv,
                    "보유포트폴리오": portfolio_str if portfolio_str else "없음"
                })
            df_export = pd.DataFrame(export_records)
            # 한국어 깨짐 방지용 utf-8-sig 인코딩
            csv_data = df_export.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📊 학생 투자 데이터 다운로드 (CSV)",
                data=csv_data,
                file_name=f"smu_stock_game_round_{shared_data['round']}.csv",
                mime="text/csv"
            )
        else:
            st.caption("추출할 데이터가 없습니다.")

        st.divider()

        # 관리자용 실시간 랭킹 보드
        st.subheader("🏆 실시간 학생 랭킹")
        if shared_data["players"]:
            leaderboard = []
            for p_name, p_info in shared_data["players"].items():
                p_portfolio = p_info.get("portfolio", {})
                p_sv = sum(next((s['현재가'] for s in shared_data["stocks"] if s['종목명'] == n), 0) * q for n, q in p_portfolio.items())
                leaderboard.append((p_name, p_info.get("cash", 1000000) + p_sv))
                
            sorted_board = sorted(leaderboard, key=lambda x: x[1], reverse=True)
            for rank, (name, asset) in enumerate(sorted_board, 1):
                st.write(f"{rank}위: {name} ({asset:,}원)")
        else:
            st.caption("아직 접속한 학생이 없습니다.")
            
        st.divider()
        
        # 🚨 사이드카 기능
        st.subheader("🚨 시장 비상 통제")
        if shared_data.get("sidecar_active", False):
            if st.button("✅ 사이드카 해제 (거래 재개)", type="primary"):
                db.reference('/sidecar_active').set(False)
                st.rerun()
        else:
            if st.button("🛑 사이드카 발동 (거래 중지)"):
                db.reference('/sidecar_active').set(True)
                st.rerun()

        st.divider()

        # 게임 진행 컨트롤
        st.subheader("👨‍🏫 진행 컨트롤")
        st.write(f"현재 상태: **{shared_data['phase']}**")
        
        if not shared_data.get("is_ended", False):
            # 1단계 뉴스 발표
            if st.button("📰 1단계: 새로운 뉴스 발표"):
                if shared_data['phase'] == "뉴스발표됨":
                    st.warning("이미 뉴스가 발표되었습니다. 먼저 [주가 변동 적용]을 눌러주세요.")
                else:
                    new_round = shared_data["round"] + 1
                    available_scenarios = [s for s in scenarios_list if s["news"] not in shared_data.get("used_scenarios", [])]
                    
                    if available_scenarios:
                        chosen_scenario = random.choice(available_scenarios)
                        used_scenarios = shared_data.get("used_scenarios", [])
                        used_scenarios.append(chosen_scenario["news"])
                        
                        db.reference('/').update({
                            "round": new_round,
                            "used_scenarios": used_scenarios,
                            "news": f"제 {new_round}라운드 뉴스: {chosen_scenario['news']}",
                            "upcoming_scenario": chosen_scenario,
                            "phase": "뉴스발표됨"
                        })
                        st.success(f"제 {new_round}라운드 뉴스가 발표되었습니다!")
                    else:
                        db.reference('/').update({
                            "news": "준비된 모든 경제 시나리오가 소진되었습니다.",
                            "phase": "대기"
                        })
                        st.error("시나리오가 모두 소진되었습니다!")
                    st.rerun()
            
            # 2단계 주가 반영
            if st.button("📉 2단계: 시장 주가 변동 적용"):
                if shared_data['phase'] != "뉴스발표됨":
                    st.warning("먼저 1단계 뉴스를 발표해야 합니다.")
                else:
                    chosen_scenario = shared_data.get("upcoming_scenario", {})
                    updated_stocks = []
                    
                    for stock in shared_data["stocks"]:
                        sector = stock["AC터" if "AC터" in stock else "섹터"]
                        if "[블랙]" in chosen_scenario.get("news", ""):
                            change_rate = random.uniform(-0.30, -0.15)
                        else:
                            change_rate = random.uniform(-0.03, 0.03) 
                            if sector in chosen_scenario.get("up", []):
                                change_rate = random.uniform(0.10, 0.25)
                            elif sector in chosen_scenario.get("down", []):
                                change_rate = random.uniform(-0.20, -0.05)
                                
                        stock['현재가'] = int(stock['현재가'] * (1 + change_rate))
                        updated_stocks.append(stock)
                        
                    db.reference('/').update({
                        "stocks": updated_stocks,
                        "phase": "주가반영됨"
                    })
                    st.success("주가 변동 완료!")
                    st.rerun()

            st.divider()
                
            if st.button("🏁 게임 조기 종료하기"):
                db.reference('/').update({
                    "is_ended": True,
                    "news": "게임을 종료합니다. 최종 수익률을 확인하세요!"
                })
                st.rerun()
                
        # 리셋 버튼
        if st.button("🚨 게임 전체 초기화"):
            root_ref.delete() # DB 전체 삭제 후 리셋 유도
            st.session_state.clear()
            st.rerun()

# 7. 대시보드
col_header, col_refresh = st.columns([4, 1])
with col_header:
    st.subheader(f"👤 참가자: {player} | 현재 진행: 제 {shared_data.get('round', 0)} 라운드")
with col_refresh:
    if st.button("🔄 시장 업데이트"):
        st.rerun()

if shared_data.get("is_ended", False):
    st.error(f"🏁 {shared_data['news']}")
    st.success(f"🎉 **{player}님의 최종 성적: 총 자산 {total_assets:,}원 (수익률: {((total_assets-1000000)/1000000)*100:.1f}%)**")
else:
    if shared_data['phase'] == "뉴스발표됨":
        st.error(f"📰 **[경제 뉴스 발송됨]** {shared_data['news']}")
        st.info("💡 **[투자 시간]** 뉴스를 분석하여 현재 주가로 매매하세요!")
    elif shared_data['phase'] == "주가반영됨":
        st.success(f"📉 **[주가 변동 완료]** {shared_data['news']}에 대한 시장 반응이 나타났습니다.")
        st.warning("다음 라운드 뉴스를 기다리세요.")
    else:
        st.info(f"📰 대기 중: {shared_data['news']}")

col1, col2, col3 = st.columns(3)
col1.metric("나의 총 자산", f"{total_assets:,} 원", f"{total_assets - 1000000:,} 원")
col2.metric("나의 현금 자산", f"{p_data.get('cash', 1000000):,} 원")
col3.metric("나의 주식 자산", f"{stock_value:,} 원")

st.write("📦 **상세 보유 종목**")
active_portfolio = {k: v for k, v in p_data.get("portfolio", {}).items() if v > 0}
if not active_portfolio:
    st.caption("보유 중인 주식이 없습니다.")
else:
    cols = st.columns(2)
    for i, (name, qty) in enumerate(active_portfolio.items()):
        with cols[i % 2]:
            st.write(f"- {name}: {qty}주")
st.divider()

# 8. 주식 거래소 (Firebase 개별 노드 업데이트 방식으로 변경)
if not shared_data.get("is_ended", False):
    st.subheader("🛒 주식 거래하기")
    
    if shared_data.get("sidecar_active", False):
        st.error("🚨 **[사이드카 발동]** 시장 변동성이 극심하여 현재 모든 주식의 매수 및 매도 거래가 일시 중지되었습니다. 관리자의 통제를 기다리세요.")
    else:
        stock_names = [s['종목명'] for s in shared_data["stocks"]]
        selected_stock_name = st.selectbox("거래할 종목을 선택하세요", stock_names)
        selected_stock = next(s for s in shared_data["stocks"] if s['종목명'] == selected_stock_name)

        st.info(f"💡 **종목 설명:** {selected_stock['설명']} | **현재가:** {selected_stock['현재가']:,}원")
        
        owned_qty = p_data.get("portfolio", {}).get(selected_stock_name, 0)
        st.write(f"💼 현재 보유 수량: **{owned_qty}주**")

        trade_type = st.radio("거래 종류를 선택하세요", ["매수 (살 때)", "매도 (팔 때)"], horizontal=True)
        trade_qty = st.number_input("거래 수량", min_value=0, step=1)
        
        if st.button("주문 전송"):
            total_cost = selected_stock['현재가'] * trade_qty
            
            if trade_type == "매수 (살 때)":
                if total_cost > p_data.get("cash", 1000000):
                    st.error("❌ 잔고가 부족합니다!")
                elif trade_qty > 0:
                    new_cash = p_data.get("cash", 1000000) - total_cost
                    new_qty = owned_qty + trade_qty
                    
                    # 다른 유저를 건드리지 않고 해당 유저 노드만 타겟 업데이트 (렉 방지 핵심)
                    db.reference(f'/players/{player}').update({
                        "cash": new_cash,
                        f"portfolio/{selected_stock_name}": new_qty
                    })
                    st.success(f"✅ {selected_stock_name} {trade_qty}주 매수 완료!")
                    st.rerun()
                    
            elif trade_type == "매도 (팔 때)":
                if trade_qty > owned_qty:
                    st.error("❌ 보유한 수량보다 많이 팔 수 없습니다!")
                elif trade_qty > 0:
                    new_cash = p_data.get("cash", 1000000) + total_cost
                    new_qty = owned_qty - trade_qty
                    
                    db.reference(f'/players/{player}').update({
                        "cash": new_cash,
                        f"portfolio/{selected_stock_name}": new_qty
                    })
                    st.success(f"✅ {selected_stock_name} {trade_qty}주 매도 완료!")
                    st.rerun()
                    
    st.divider()

# 9. 주식 시장 표
st.subheader("🏦 오늘의 주식 시장")
df_display = pd.DataFrame(shared_data["stocks"])[["섹터", "종목명", "현재가"]]
df_display.columns = ["섹터", "종목명", "현재가(원)"]
df_display.index = df_display.index + 1
st.dataframe(df_display.style.format({"현재가(원)": "{:,}"}), use_container_width=True)

with st.expander("📖 종목별 전체 설명 보기"):
    for stock in shared_data["stocks"]:
        st.write(f"**{stock['종목명']}**: {stock['설명']}")
