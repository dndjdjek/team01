from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from logic import (SERVICE, PAY, RANKS, COLORS, SOURCE_STATS, SOURCE_PAY,
                   SOURCE_SERVICE, SOURCE_SERVICE_ALL, SOURCE_APPLY, discharge_date,
                   next_semester, semester_name, pay_schedule, compare,
                   recommend, clean_stats)

st.set_page_config(page_title='MILI PLAN | 군 입영 설계', page_icon='🗓️', layout='wide')
BASE=Path(__file__).resolve().parent
TODAY=datetime.now(ZoneInfo('Asia/Seoul')).date()
DEFAULT_START=max(TODAY, date(2027,5,4))
DATE_MIN=date(2000,1,1)
DATE_MAX=date(2095,12,31)
RANK_COLORS={'이병':'#9dbcb3','일병':'#659d92','상병':'#377d72','병장':'#14564c'}

st.markdown('''<style>
.block-container {max-width: 1250px; padding-top: 2rem; padding-bottom: 3rem;}
.hero {background: linear-gradient(115deg,#123c35,#22675a); color:#fff; border-radius:18px; padding:28px 32px; margin-bottom:18px;}
.hero small {color:#c0e3d9; letter-spacing:0.12em; font-weight:700;}
.hero h1 {font-size:2.25rem; color:white; margin:4px 0 5px; padding:0;}
.hero p {color:#e2f1ed; margin:0; line-height:1.55;}
[data-testid="stMetric"] {border:1px solid rgba(127,127,127,.24); border-radius:12px; padding:15px;}
</style>''', unsafe_allow_html=True)

@st.cache_data
def load_data():
    recruit=clean_stats(pd.read_csv(BASE/'recruitment.csv'))
    pay=pd.read_csv(BASE/'pay_history.csv')
    return recruit,pay

recruit,history=load_data()

def chart(fig):
    fig.update_layout(margin=dict(l=10,r=10,t=35,b=10),legend_title_text='',font=dict(size=13))
    st.plotly_chart(fig,use_container_width=True)

def download(df,name,key):
    st.download_button('CSV 다운로드',df.to_csv(index=False).encode('utf-8-sig'),file_name=name,mime='text/csv',key=key)

def money(n):
    return f'{n/10000:,.1f}만 원' if n%10000 else f'{n//10000:,}만 원'

def hero(title,description):
    st.markdown(f'<div class="hero"><small>MILI PLAN / MILITARY LIFE PLANNER</small><h1>{title}</h1><p>{description}</p></div>',unsafe_allow_html=True)

with st.sidebar:
    st.title('MILI PLAN')
    st.caption('대학생을 위한 병역 · 학업 · 재정 설계')
    page=st.radio('메뉴', ['홈 / 전역일 계산','맞춤형 입영 추천','봉급 및 저축 분석','군별 입영 통계','데이터 및 서비스 안내'])
    st.divider()
    st.markdown('**공통 설정**')
    branch=st.selectbox('희망 군별',list(SERVICE))
    start=st.date_input('입영일',value=DEFAULT_START,min_value=DATE_MIN,max_value=DATE_MAX)
    buffer=st.slider('전역 후 복학 준비기간(일)',0,60,14)
    st.caption('전역 다음 날부터 준비기간을 계산합니다.')
    st.divider()
    st.markdown(f'[병무청 공식 홈페이지]({SOURCE_APPLY})')
    st.caption('학업 계획용 모의 서비스 · 실제 입영 신청 기능 없음')

if page=='홈 / 전역일 계산':
    hero('나의 군 생활, 미리 설계하기','입영일부터 전역, 복학까지 한 화면에서 비교하고 나에게 맞는 계획을 찾아보세요.')
    end=discharge_date(start,branch)
    sem=next_semester(end,buffer)
    total=(end-start).days+1
    completed=min(total,max(0,(TODAY-start).days))
    a,b,c,d=st.columns(4)
    a.metric('복무기간',f'{SERVICE[branch]}개월')
    b.metric('예상 전역일',end.strftime('%Y.%m.%d'))
    c.metric('복학 예상 학기',semester_name(sem))
    d.metric('예상 기본봉급',money(int(pay_schedule(branch)['기본 봉급'].sum())))
    st.subheader('복무 진행 상태')
    if TODAY<start: st.info(f'입영까지 D-{(start-TODAY).days}일 남았습니다.')
    elif TODAY>end: st.success('예상 복무기간이 종료되었습니다.')
    else: st.info(f'전역까지 {(end-TODAY).days}일 남았습니다.')
    st.progress(completed/total,text=f'완료한 복무일 {completed:,} / {total:,}일 ({completed/total:.1%})')
    st.subheader('같은 입영일, 다른 군별 결과')
    comp=compare(start,buffer)
    timeline=comp.assign(입영일=pd.Timestamp(start), 종료=pd.to_datetime(comp['예상 전역일'])+pd.Timedelta(days=1))
    fig=px.timeline(timeline,x_start='입영일',x_end='종료',y='군별',color='군별',color_discrete_map=COLORS,hover_data=['복무기간(개월)','복학 예상 학기'])
    fig.update_yaxes(autorange='reversed'); fig.update_layout(showlegend=False,height=300,xaxis_title='복무 일정',yaxis_title='')
    chart(fig)
    st.dataframe(comp.drop(columns=['복학 기준일']),hide_index=True,use_container_width=True,column_config={'예상 기본봉급(원)':st.column_config.NumberColumn(format='%,d 원')})
    download(comp,'군별_입영계획.csv','homecsv')
    st.caption('전역일은 입영일 + 복무 개월 수 − 1일로 계산한 예상값입니다. 복학 기준일은 3월 1일 또는 9월 1일이며 실제 학칙과 다를 수 있습니다. 봉급은 2026년 단가 고정 모형입니다.')

elif page=='맞춤형 입영 추천':
    hero('나에게 맞는 입영 시기 찾기','희망 복학 학기와 입영 가능 기간을 설정하면 군별 가능한 입영 시점을 역산합니다.')
    l,r=st.columns(2)
    with l:
        earliest=st.date_input('입영 가능 시작일',DEFAULT_START,min_value=DATE_MIN,max_value=DATE_MAX)
        latest=st.date_input('입영 가능 마지막 날',max(DEFAULT_START,date(DEFAULT_START.year,12,31)),min_value=DATE_MIN,max_value=DATE_MAX)
    with r:
        y=st.number_input('희망 복학 연도',min_value=TODAY.year,max_value=2098,value=min(TODAY.year+3,2098),step=1)
        semester=st.radio('희망 복학 학기',['1학기 (3월)','2학기 (9월)'],horizontal=True)
    selected=st.multiselect('비교할 군별',list(SERVICE),default=list(SERVICE))
    priority=st.radio('추천 우선순위',['짧은 복무기간','늦은 입영일','높은 예상 봉급'],horizontal=True)
    target=date(int(y),3 if semester.startswith('1') else 9,1)
    if earliest>latest: st.error('입영 가능 마지막 날은 시작일보다 빠를 수 없습니다.')
    elif not selected: st.warning('비교할 군별을 하나 이상 선택하세요.')
    else:
        result=recommend(earliest,latest,target,buffer,selected,priority)
        feasible=result[result['희망 학기 가능']]
        a,b,c=st.columns(3)
        a.metric('희망 복학 기준일',target.isoformat()); b.metric('가능한 군별',f'{len(feasible)} / {len(selected)}'); c.metric('준비기간',f'{buffer}일')
        if not feasible.empty:
            best=feasible.iloc[0]
            tied=feasible[(feasible['복무기간(개월)']==best['복무기간(개월)']) & (feasible['추천 입영일']==best['추천 입영일']) & (feasible['예상 기본봉급(원)']==best['예상 기본봉급(원)'])]
            st.success(f"추천: {' · '.join(tied['군별'])} | 입영 {best['추천 입영일']} → 예상 전역 {best['예상 전역일']}")
            st.write(f"복학 준비기간을 제외해도 {best['복학 여유일']}일의 여유가 있습니다. 선택한 우선순위: {priority}.")
        else:
            st.warning('현재 조건에서는 희망 학기 복학이 어렵습니다. 입영 가능 시작일을 앞당기거나 희망 학기를 늦춰보세요.')
        fig=px.bar(result,x='군별',y='복학 여유일',color='군별',color_discrete_map=COLORS,text='복학 여유일')
        fig.add_hline(y=0,line_dash='dash',annotation_text='희망 복학 가능 기준'); fig.update_layout(showlegend=False,yaxis_title='준비기간 제외 여유일 (일)',height=320)
        chart(fig)
        display=result.copy(); display['희망 학기 가능']=display['희망 학기 가능'].map({True:'가능',False:'어려움'})
        st.dataframe(display,hide_index=True,use_container_width=True)
        download(display,'맞춤형_입영추천.csv','reccsv')
        st.caption('가능한 경우 희망 학기에 맞는 가장 늦은 입영일을 계산합니다. 불가능한 경우 가장 빠른 입영일로 비교합니다. 실제 모집 일정·공석·지원 자격·선발 가능성은 반영하지 않습니다. 과거 입영일은 시뮬레이션용입니다.')

elif page=='봉급 및 저축 분석':
    hero('군 생활 재정 시뮬레이션','계급별 봉급과 월 생활비를 입력해 전역 시점에 남길 수 있는 금액을 추정하세요.')
    df=pay_schedule(branch)
    a,b=st.columns(2)
    with a: expense=st.number_input('월 생활비 (원)',min_value=0,max_value=2000000,value=200000,step=50000)
    with b: deposit=st.number_input('월 별도 저축 목표 (원)',min_value=0,max_value=2000000,value=300000,step=50000)
    df['생활비']=expense
    df['목표 저축 가능액']=(df['기본 봉급']-expense).clip(lower=0,upper=deposit)
    df['생활비 차감 잔액']=df['기본 봉급']-expense
    df['누적 잔액']=df['생활비 차감 잔액'].cumsum()
    total=int(df['기본 봉급'].sum()); residual=int(df['생활비 차감 잔액'].sum()); saving=int(df['목표 저축 가능액'].sum())
    a,b,c=st.columns(3); a.metric('예상 총 기본봉급',money(total)); b.metric('생활비 차감 잔액',money(residual)); c.metric('목표 저축 가능액',money(saving))
    if (df['생활비 차감 잔액']<deposit).any(): st.warning('일부 복무 개월에는 생활비 차감 후 목표 저축액을 채우기 어렵습니다.')
    fig=px.bar(df,x='복무 개월차',y='기본 봉급',color='계급',category_orders={'계급':RANKS},color_discrete_map=RANK_COLORS,barmode='group'); fig.update_layout(yaxis_title='월 기본봉급(원)',height=320)
    chart(fig)
    fig=px.line(df,x='복무 개월차',y=['누적 봉급','누적 잔액'],markers=True); fig.update_layout(yaxis_title='누적 금액(원)',height=320)
    chart(fig)
    st.dataframe(df,hide_index=True,use_container_width=True); download(df,'봉급_저축_시뮬레이션.csv','paycsv')
    st.caption('2026년 봉급을 전체 복무기간에 고정하고 이병 2개월·일병 6개월·상병 6개월·나머지 병장으로 가정했습니다. 실제 진급일, 월 일할 계산, 수당, 적금 이자·정부 매칭지원금, 정책 변동은 제외합니다. 저축 가능액은 잔액 중 일부이므로 두 금액을 더하면 안 됩니다.')
    st.subheader('실제 병사 봉급 추이 (2017–2026)')
    h=history.melt(id_vars='연도',var_name='계급',value_name='월 봉급')
    fig=px.line(h,x='연도',y='월 봉급',color='계급',markers=True,color_discrete_map=RANK_COLORS,category_orders={'계급':RANKS}); fig.update_xaxes(dtick=1); chart(fig)
    st.markdown(f'출처: [국가지표체계 계급별 병사봉급추이]({SOURCE_PAY})')

elif page=='군별 입영 통계':
    hero('공공데이터로 보는 군별 입영 현황','2023–2025년 병무청 모집병 입영 실적을 연도 및 군별로 분석합니다.')
    years=st.multiselect('연도 선택',sorted(recruit['연도'].unique().tolist()),default=[2023,2024,2025])
    branches=st.multiselect('군별 선택',list(SERVICE),default=list(SERVICE))
    if not years or not branches: st.warning('연도와 군별을 하나 이상 선택하세요.')
    else:
        data=recruit[recruit['연도'].isin(years)&recruit['군별'].isin(branches)].copy()
        planned=int(data['모집 계획'].sum()); actual=int(data['입영 인원'].sum()); ratio=actual/planned*100
        a,b,c=st.columns(3); a.metric('선택 범위 모집 계획',f'{planned:,}명'); b.metric('선택 범위 실제 입영',f'{actual:,}명'); c.metric('계획 대비 입영률',f'{ratio:.1f}%')
        left,right=st.columns(2)
        with left:
            st.subheader('군별 실제 입영 인원')
            fig=px.bar(data,x='군별',y='입영 인원',color=data['연도'].astype(str),barmode='group'); fig.update_layout(height=350); chart(fig)
        with right:
            st.subheader('연도별 입영률 변화')
            fig=px.line(data.sort_values('연도'),x='연도',y='입영률(%)',color='군별',markers=True,color_discrete_map=COLORS); fig.add_hline(y=100,line_dash='dash'); fig.update_xaxes(dtick=1); fig.update_layout(height=350); chart(fig)
        st.subheader('모집 계획과 실제 입영 비교')
        long=data.melt(id_vars=['연도','군별'],value_vars=['모집 계획','입영 인원'],var_name='구분',value_name='인원')
        long['연도']=long['연도'].astype(str)
        fig=px.bar(long,x='군별',y='인원',color='구분',barmode='group',facet_col='연도',color_discrete_sequence=['#a8b6b2','#287d6d']); chart(fig)
        st.subheader('데이터 기반 인사이트')
        recent=data[data['연도']==max(years)]
        top=recent.loc[recent['입영 인원'].idxmax()]; highest=recent.loc[recent['입영률(%)'].idxmax()]
        st.info(f"선택한 최신 연도({max(years)}년)에서 입영 인원이 가장 많은 군은 {top['군별']}({top['입영 인원']:,}명)이며, 계획 대비 입영률이 가장 높은 군은 {highest['군별']}({highest['입영률(%)']:.1f}%)입니다.")
        annual=data.groupby('연도',as_index=False)[['모집 계획','입영 인원']].sum().sort_values('연도')
        if len(annual)>1:
            first,last=annual.iloc[0],annual.iloc[-1]; change=(last['입영 인원']/first['입영 인원']-1)*100
            st.write(f"선택 범위의 실제 입영 인원은 {int(first['연도'])}년 {int(first['입영 인원']):,}명에서 {int(last['연도'])}년 {int(last['입영 인원']):,}명으로 {abs(change):.1f}% {'증가' if change>=0 else '감소'}했습니다.")
        st.dataframe(data,hide_index=True,use_container_width=True); download(data,'군별_모집병_입영통계.csv','statscsv')
        with st.expander('데이터 품질 및 전처리 확인'):
            st.write(f'원본 행 수: {len(recruit)}개 / 필터 결과: {len(data)}개')
            st.write(f'결측값: {int(recruit.isna().sum().sum())}개 / 중복 행: {int(recruit.duplicated().sum())}개')
            st.write('입영률(%) = 실제 입영 인원 ÷ 모집 계획 × 100. 계획 대비 차이 = 실제 입영 인원 − 모집 계획.')
    st.markdown(f'출처: [국가지표체계 각 군 현역병 모집 입영 현황]({SOURCE_STATS})')
    st.caption('모집병 실적이며 징집병 전체나 지원자 수가 아닙니다. 입영률은 경쟁률·합격확률이 아니며 100%를 초과할 수 있습니다. 실시간 공석이나 선발 정보는 제공하지 않습니다.')

else:
    hero('데이터와 서비스 안내','출처, 분석 방법 및 프로젝트의 한계를 투명하게 공개합니다.')
    st.markdown(f'''### 프로젝트 목적
대학생이 학업 단절을 줄이고 복무기간 및 재정계획을 미리 비교할 수 있도록 지원합니다.

### 데이터 출처
- [병무청 복무기간 안내(군별)]({SOURCE_SERVICE_ALL}) — 육군·해병대 18개월, 해군 20개월, 공군 21개월
- [병무청 입영신청 절차]({SOURCE_SERVICE})
- [국가지표체계 모집병 입영 현황]({SOURCE_STATS}) — 2023~2025년, 12개 군별·연도별 관측치
- [국가지표체계 계급별 병사봉급추이]({SOURCE_PAY}) — 2017~2026년

### 분석 방식
1. CSV 파일을 pandas로 불러오고 모집 계획과 입영 인원으로 입영률을 계산합니다.
2. 입영일과 군별 복무기간으로 예상 전역일을 산출합니다.
3. 전역 후 준비기간과 희망 학기 시작일을 비교하여 가능한 입영 마감일을 역산합니다.
4. 선택한 우선순위로 군별 결과를 정렬합니다.
5. Plotly로 결과를 시각화하고 CSV로 내려받을 수 있도록 제공합니다.

### 한계와 주의사항
- 공개 통계표를 CSV로 옮긴 정적 자료입니다. 실시간 API 연동이 아닙니다.
- 실제 전역일, 복학 신청기간 및 수강 가능 여부는 소속 군과 학교에서 확인해야 합니다.
- 추천 날짜는 실제 입영 가능 날짜나 모집 공석을 의미하지 않습니다.
- 예상 봉급은 2026년 단가 고정, 단순 진급기간 가정의 시뮬레이션입니다.
- 입력한 개인정보를 서버에 별도로 저장하지 않도록 설계했습니다.
''')
    st.download_button('모집 입영 원본 CSV', (BASE/'recruitment.csv').read_bytes(),file_name='recruitment.csv',mime='text/csv')
    st.download_button('봉급 추이 원본 CSV', (BASE/'pay_history.csv').read_bytes(),file_name='pay_history.csv',mime='text/csv')

st.divider()
st.caption('MILI PLAN · 학업 프로젝트용 비공식 서비스 | 실제 입영·전역·복학 정보는 관계 기관의 안내를 확인하세요.')
