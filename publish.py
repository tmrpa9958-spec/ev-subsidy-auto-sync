import os,json,boto3,sys
from pathlib import Path
from botocore.exceptions import ClientError
p=Path(sys.argv[1]); data=p.read_bytes(); new=json.loads(data); assert new['schema']==1 and len(new['regions'])>=150 and len(new['models'])>1000
s=boto3.client('s3',endpoint_url=os.environ['R2_ENDPOINT'],aws_access_key_id=os.environ['R2_ACCESS_KEY_ID'],aws_secret_access_key=os.environ['R2_SECRET_ACCESS_KEY'],region_name='auto'); bucket=os.environ['R2_BUCKET']; latest='subsidy_latest.json'; backup='subsidy_backup.json'
def put(key,body): s.put_object(Bucket=bucket,Key=key,Body=body,ContentType='application/json',CacheControl='no-store')
try: old=s.get_object(Bucket=bucket,Key=latest)['Body'].read()
except ClientError as e:
 if e.response['Error']['Code'] not in ('NoSuchKey','404','NotFound'): raise
 old=None
if old:
 prev=json.loads(old); assert prev['schema']==1 and len(prev['regions'])>=150 and len(prev['models'])>1000
 assert new['downloadedAt']>=prev['downloadedAt'] and int(new['year'])>=int(prev['year']), 'Older snapshot rejected'
 if new['digest']!=prev['digest']: put(backup,old)
 elif new['downloadedAt']==prev['downloadedAt']: print('No change'); sys.exit(0)
else: put(backup,data)
put(latest,data); print('R2 PUBLISH SUCCESS',new['downloadedAt'])
