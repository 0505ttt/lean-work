"""Reference implementation and the 16 ticket faults used for both rounds."""

API="""def list_tickets(rows, page=1, size=20, status=None):
    if page <= 0 or size <= 0:
        raise ValueError("page and size must be positive")
    chosen = [r for r in rows if status is None or r['status'] == status]
    ordered = sorted(chosen,key=lambda r: (r['updated_at'],-r['id']),reverse=True)
    start = (page-1)*size
    items = ordered[start:start+size]
    return dict(items=items,total=len(ordered),page=page,size=size)
"""
M_API=[
 ('页偏移量漏乘条数','start = (page-1)*size','start = page-1'),
 ('分页起点多移一位','start = (page-1)*size','start = (page-1)*size + int(page>1)'),
 ('每页多返回一条','start+size]','start+size+1]'),
 ('忽略状态筛选',"status is None or r['status'] == status","True"),
 ('把空字符串当作未筛选','status is None','not status'),
 ('遗漏筛选的总数','total=len(ordered)','total=len(rows)'),
 ('总数误用当页条数','total=len(ordered)','total=len(items)'),
 ('末页之后丢失总数','total=len(ordered)','total=(len(ordered) if items else 0)'),
 ('时间排序倒置','reverse=True','reverse=False'),
 ('相同时间按 ID 反排',"-r['id']","r['id']"),
 ('相同时间沿用输入顺序',"-r['id']","0"),
 ('相同时间按字符串比较',"ordered = sorted(chosen,key=lambda r: (r['updated_at'],-r['id']),reverse=True)","ordered = sorted(sorted(chosen,key=lambda r:str(r['id'])),key=lambda r:r['updated_at'],reverse=True)"),
 ('改变原始列表顺序','    start =',"    rows.sort(key=lambda r:r['updated_at'],reverse=True)\n    start ="),
 ('改写输入工单内容','    start =',"    for row in chosen: row['seen'] = True\n    start ="),
 ('返回的页码被重置','page=page','page=1'),
 ('返回的每页条数被重置','size=size','size=20'),
]
