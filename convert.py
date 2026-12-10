import openpyxl,json,sys,datetime,re,hashlib
from pathlib import Path

def convert(path):
 w=openpyxl.load_workbook(path,read_only=False,data_only=True)
 def rows(sheet, required):
  it=iter(w[sheet].values); head=next(it); assert all(x in head for x in required), f'{sheet}: schema changed'; return [dict(zip(head,r)) for r in it if r[0] is not None]
 keys=['관리번호','기준년도','시도','지역구분','접수상태','공고대수(전체)','접수대수(전체)','선정대수(전체)','출고대수(전체)','선정잔여(전체)','출고잔여(전체)','예산소진율(%)','비고','최종 신청마감','접수방법','담당부서','연락처']
 rs=rows('요약',keys); ms=rows('모델별_지방비',['관리번호','제조사','모델명','국비(만원)','지방비(만원)','총지원금(만원)','지원여부','전환 포함 총액(만원)']); ds=rows('상세_대수정보',['관리번호','구분','전체','일반','우선순위','법인·기관','택시']); ns=rows('공고별_일정',['관리번호','공고명','게시일','접수시작','접수마감','신청마감']); info=dict(w['안내'].values); w.close()
 ids={r['관리번호'] for r in rs}; years={str(r['기준년도']) for r in rs}; assert len(ids)==len(rs) and 150<=len(ids)<=250 and len(years)==1 and len(ms)>1000, 'Incomplete snapshot'; assert all(m['관리번호'] in ids for m in ms); assert '전기승용' in str(info['조회 조건']) and '지역 전체' in str(info['조회 조건']); year=years.pop(); stamp=str(info['다운로드 시각']); datetime.datetime.strptime(stamp,'%Y-%m-%d %H:%M:%S'); assert stamp.startswith(year+'-') or int(stamp[:4])==int(year)+1
 regions=[]
 for r in rs:
  id=r['관리번호']; region=dict(zip(['id','year','province','name','status','allocated','applied','selected','delivered','remainingSelected','remainingDelivered','used','notice','deadline','method','department','phone'],[r[k] for k in keys])); region['detail']=[{k:d[k] for k in ['구분','전체','일반','우선순위','법인·기관','택시']} for d in ds if d['관리번호']==id]; region['announcements']=[{k:n[k] for k in ['공고명','게시일','접수시작','접수마감','신청마감']} for n in ns if n['관리번호']==id]; regions.append(region)
 models=[dict(region=m['관리번호'],name=m['모델명'],national=m['국비(만원)'],local=m['지방비(만원)'],total=m['총지원금(만원)'],support=m['지원여부'],conversion=m['전환 포함 총액(만원)'],type=m.get('세부차종'),battery=m.get('배터리'),range=m.get('주행거리')) for m in ms if m['제조사']=='기아']; assert len(models)>1000 and len({m['region'] for m in models})>=150,'Kia data missing'; assert all(r['detail'] for r in regions)
 content=dict(year=year,regions=regions,models=models,totalModelRows=len(ms)); raw=json.dumps(content,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode(); return dict(schema=1,downloadedAt=stamp,source='기후에너지환경부 보조금관리시스템(한국환경공단)',digest=hashlib.sha256(raw).hexdigest(),**content)
if __name__=='__main__':
 d=convert(sys.argv[1]); Path(sys.argv[2]).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8'); print('VALIDATION SUCCESS',len(d['regions']),len(d['models']),d['downloadedAt'])
