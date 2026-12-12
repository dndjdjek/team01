from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
import pandas as pd

SERVICE = {'육군': 18, '해군': 20, '공군': 21, '해병대': 18}
PAY = {'이병': 750000, '일병': 900000, '상병': 1200000, '병장': 1500000}
RANKS = list(PAY)
COLORS = {'육군':'#47795a','해군':'#3479a7','공군':'#6b80d1','해병대':'#c7604f'}
SOURCE_STATS = 'https://www.index.go.kr/unity/potal/eNara/sub/showStblGams3.do?freq=Y&idx_cd=2841&period=N&stts_cd=284101'
SOURCE_PAY = 'https://www.index.go.kr/unity/potal/eNara/sub/showStblGams3.do?freq=Y&idx_cd=1700&period=N&stts_cd=170001'
SOURCE_SERVICE = 'https://www.mma.go.kr/contents.do?mc=mma0000728'
SOURCE_SERVICE_ALL = 'https://www.mma.go.kr/seoul/contents.do?mc=usr0000041'
SOURCE_APPLY = 'https://www.mma.go.kr/'

def discharge_date(start, branch):
    return start + relativedelta(months=SERVICE[branch]) - timedelta(days=1)

def next_semester(end, buffer=0):
    ready = end + timedelta(days=1+buffer)
    for y in range(ready.year, ready.year+3):
        for m in (3, 9):
            d = date(y,m,1)
            if d >= ready:
                return d
    raise ValueError('학기 계산 범위 초과')

def semester_name(d):
    return f'{d.year}년 {1 if d.month == 3 else 2}학기'

def pay_schedule(branch):
    months = SERVICE[branch]
    ranks = ['이병']*2 + ['일병']*6 + ['상병']*6 + ['병장']*(months-14)
    df = pd.DataFrame({'복무 개월차':range(1,months+1),'계급':ranks})
    df['기본 봉급'] = df['계급'].map(PAY)
    df['누적 봉급'] = df['기본 봉급'].cumsum()
    return df

def compare(start, buffer=0):
    rows=[]
    for branch, months in SERVICE.items():
        end = discharge_date(start,branch)
        semester = next_semester(end,buffer)
        rows.append({'군별':branch,'복무기간(개월)':months,'예상 전역일':end,'복학 예상 학기':semester_name(semester),'복학 기준일':semester,'예상 기본봉급(원)':int(pay_schedule(branch)['기본 봉급'].sum())})
    return pd.DataFrame(rows)

def latest_start(branch, target, buffer=0):
    # 달력의 월말 보정 때문에 역산값 주변을 직접 검사한다.
    guess = target - timedelta(days=buffer) - relativedelta(months=SERVICE[branch])
    valid = [guess + timedelta(days=i) for i in range(-7,8) if discharge_date(guess + timedelta(days=i),branch)+timedelta(days=buffer+1)<=target]
    return max(valid)

def recommend(earliest, latest, target, buffer, branches, priority):
    rows=[]
    for branch in branches:
        deadline=latest_start(branch,target,buffer)
        chosen=min(latest,deadline)
        possible=chosen>=earliest
        chosen=chosen if possible else earliest
        end=discharge_date(chosen,branch)
        margin=(target-end).days-1-buffer
        rows.append({'군별':branch,'복무기간(개월)':SERVICE[branch],'추천 입영일':chosen,'예상 전역일':end,'복학 여유일':margin,'희망 학기 가능':possible,'입영 마감 기준일':deadline,'예상 기본봉급(원)':int(pay_schedule(branch)['기본 봉급'].sum())})
    df=pd.DataFrame(rows)
    cols={'짧은 복무기간':['희망 학기 가능','복무기간(개월)','추천 입영일'], '늦은 입영일':['희망 학기 가능','추천 입영일','복무기간(개월)'], '높은 예상 봉급':['희망 학기 가능','예상 기본봉급(원)','복무기간(개월)']}[priority]
    ascending={'짧은 복무기간':[False,True,False],'늦은 입영일':[False,False,True],'높은 예상 봉급':[False,False,True]}[priority]
    return df.sort_values(cols,ascending=ascending,kind='stable').reset_index(drop=True)

def clean_stats(df):
    df=df.copy()
    df['입영률(%)']=(df['입영 인원']/df['모집 계획']*100).round(1)
    df['계획 대비 차이']=df['입영 인원']-df['모집 계획']
    return df
