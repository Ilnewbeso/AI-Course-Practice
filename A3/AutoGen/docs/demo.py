import json
import pyarrow.parquet as pq

# 读取Parquet文件
table = pq.read_table('D:/AIMaster/A3/AUtoGen/docs/validation-00000-of-00001.parquet')

df = table.to_pandas()
data = df.to_json(orient='records', lines=False)

data = json.loads(data)

result = []
for row in data:
    if row['context'] not in result:
        result.append(row['context'])


with open('./docs/xtreme_context.json','w', encoding='utf-8') as out:
    json.dump(result[:87], out,ensure_ascii=False,indent=4)