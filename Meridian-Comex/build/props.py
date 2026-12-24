import json
json.dump({'timing':json.load(open('build/timing.json')),'map':json.load(open('build/map.json'))},open('props.json','w'),ensure_ascii=False)
