import sys, json
from playwright.sync_api import sync_playwright
app, shots, tag = sys.argv[1], sys.argv[2], sys.argv[3]
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width':1000,'height':720}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    answer={'ok':True}
    pg.on('dialog', lambda d: d.accept() if answer['ok'] else d.dismiss())
    pg.goto('file://'+app+'/index.html')
    def reset(): pg.evaluate('localStorage.clear()'); pg.reload()
    def fill(i,name='Мишка',desc='Бездротова',price='450',date='2026-11-20',sk='1'):
        for f,v in [('id',i),('name',name),('description',desc),('price',price),('dateAdded',date)]: pg.fill('#'+f,v)
        pg.select_option('#sklad',sk)
    def add(*a,**k): pg.click('#cancel'); fill(*a,**k); pg.click('#save')
    rows=lambda: pg.eval_on_selector_all('#rows tr','r=>r.map(t=>[...t.cells].slice(0,6).map(c=>c.textContent))')
    ids=lambda: [r[0] for r in rows()]
    err=lambda: pg.inner_text('#errors')
    shot=lambda n: pg.screenshot(path=f'{shots}/{tag}_{n}.png', full_page=True)
    def seed():
        reset(); add('10','Монітор','24 дюйми, IPS','5200','2026-11-02','0'); add('2','Клавіатура','Механічна','1850.50','2026-11-15','1'); add('1','Мишка','Бездротова','450','2026-11-20','1')
    def rec(k, ok, actual): out[k]={'ok':bool(ok),'actual':actual}
    reset(); add('1'); rec('TC01', rows()==[['1','Мишка','Бездротова','450.00','2026-11-20','1']], f'rows={rows()}')
    reset(); pg.click('#save'); rec('TC02', not rows() and 'обовʼязкові' in err(), f'rows={len(rows())}; «{err()}»'); shot('empty')
    reset(); add('1',price='abc'); rec('TC03', not rows() and 'числом' in err(), f'rows={len(rows())}; «{err()}»')
    reset(); add('1',price='-0.01'); rec('TC04', not rows() and 'відʼємною' in err(), f'rows={len(rows())}; «{err()}»'); shot('negative')
    reset(); add('1',price='0'); rec('TC05', rows() and rows()[0][3]=='0.00', f'rows={len(rows())}; Price={rows()[0][3] if rows() else "-"}')
    reset(); add('1'); add('1','Інший'); rec('TC06', len(rows())==1 and 'вже існує' in err(), f'rows={len(rows())}; «{err()}»')
    reset(); add('1'); add('01','Інший'); rec('TC07', len(rows())==1 and 'вже існує' in err(), f'rows={len(rows())}; ID={ids()}; «{err()}»'); shot('dup01')
    out['storage']=pg.evaluate('localStorage.getItem("products")')
    seed(); shot('list'); pg.locator('#rows tr',has_text='Клавіатура').get_by_text('Редагувати').click(); pg.fill('#price','1700'); shot('edit'); pg.click('#save'); pg.reload()
    r=[x for x in rows() if x[0]=='2']; rec('TC08', len(rows())==3 and r[0][3]=='1700.00', f'rows={len(rows())}; Price ID 2={r[0][3]} (після reload)')
    seed(); answer['ok']=False; pg.locator('#rows tr',has_text='Монітор').get_by_text('Видалити').click(); n1=len(rows())
    answer['ok']=True; pg.locator('#rows tr',has_text='Монітор').get_by_text('Видалити').click(); pg.reload()
    rec('TC09', n1==3 and ids()==['2','1'], f'після «Скасувати» rows={n1}; після «OK» ID={ids()}')
    seed(); s=pg.locator('[data-sort=id]'); s.click(); a=ids(); shot('sort_id'); s.click(); d=ids()
    rec('TC10', a==['1','2','10'] and d==['10','2','1'], f'1-й клік {a}; 2-й {d}')
    seed(); s=pg.locator('[data-sort=sklad]'); s.click(); a=[x[5] for x in rows()]; shot('sort_sklad'); s.click(); d=[x[5] for x in rows()]
    rec('TC11', a==['0','1','1'] and d==['1','1','0'], f'1-й клік Sklad={a}; 2-й {d}')
    reset(); add('0'); rec('TC12', ids()==['0'], f'ID={ids()}')
    reset(); add('1',name='   '); rec('TC13', not rows() and 'обовʼязкові' in err(), f'rows={len(rows())}; «{err()}»')
    seed(); pg.locator('#rows tr',has_text='Мишка').get_by_text('Редагувати').click(); pg.fill('#id','2'); pg.click('#save')
    rec('TC14', ids()==['10','2','1'] and 'вже існує' in err(), f'ID={ids()}; «{err()}»')
    reset(); add('1',price='0x10'); rec('TC15', not rows() and 'числом' in err(), f'rows={len(rows())}; Price={rows()[0][3] if rows() else "-"}'); shot('hex')
    out['errors']=errs; out['browser']=b.version
    b.close()
json.dump(out, open(f'{shots}/{tag}.json','w'), ensure_ascii=False, indent=1)
for k,v in out.items(): print(k,v)
