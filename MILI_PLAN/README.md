# MILI PLAN – 군 입영 및 복학 설계 서비스

대학생이 군별 복무기간, 입영·전역일, 복학 시기 및 재정계획을 비교하도록 돕는 Streamlit 프로젝트입니다.

## 실행

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Streamlit Community Cloud 배포

1. 이 폴더 안의 모든 파일과 `.streamlit` 폴더를 GitHub 저장소 최상위에 업로드합니다.
2. https://share.streamlit.io/ 에서 GitHub 계정을 연결하고 Create app을 선택합니다.
3. 저장소/브랜치를 지정하고 Main file path에 `app.py`를 입력합니다.
4. Deploy를 선택하고 생성된 URL을 제출합니다. API 키 및 Secrets 설정은 필요하지 않습니다.

## 파일
- `app.py`: Streamlit 화면 및 그래프
- `logic.py`: 날짜 계산, 군별 비교, 추천, 봉급, 데이터 전처리
- `recruitment.csv`: 2023–2025년 군별 모집병 계획·실제 입영 인원 (12행)
- `pay_history.csv`: 2017–2026년 계급별 기본봉급 (10행)
- `requirements.txt`: 실행 의존성
- `.streamlit/config.toml`: 테마

## 출처
- [병무청 복무제도](https://www.mma.go.kr/seoul/contents.do?mc=usr0000041)
- [국가지표체계: 각 군 현역병 모집 입영 현황](https://www.index.go.kr/unity/potal/eNara/sub/showStblGams3.do?freq=Y&idx_cd=2841&period=N&stts_cd=284101)
- [국가지표체계: 계급별 병사봉급추이](https://www.index.go.kr/unity/potal/eNara/sub/showStblGams3.do?freq=Y&idx_cd=1700&period=N&stts_cd=170001)

공개 통계표를 2026-12-12 기준으로 직접 CSV에 옮겼습니다. 실시간 API는 사용하지 않습니다. 모집병 입영률은 경쟁률이 아닙니다. 실제 입영 가능일·복학일·전역일·봉급은 공식 기관에서 확인해야 합니다.

## 시연 예시
- 입영일 2027-05-04, 육군, 복학 준비기간 14일: 예상 전역 2028-11-03, 복학 예상 2029년 1학기.
- 맞춤 추천: 2027년 입영, 2029년 1학기 복학, 짧은 복무기간 우선.
- 입영 통계: 2025년 군별 입영률 비교, 원본/필터 품질 확인 및 CSV 저장.

봉급은 2026년 단가를 전체 복무기간에 고정하고 이병 2개월, 일병 6개월, 상병 6개월, 나머지 병장으로 가정합니다. 적금 이자 및 매칭지원금과 일할 계산은 제외합니다.
