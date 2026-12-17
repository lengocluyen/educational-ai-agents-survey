"""Render Figure 1 from the checked selection records."""
if __package__:
    from .reconcile import main, selection_counts
else:
    from reconcile import main, selection_counts


def paper_flow(data, Chart):
    """Draw the checked flow at manuscript width."""
    from reportlab.lib.colors import HexColor
    from reportlab.pdfbase.pdfmetrics import stringWidth

    n = selection_counts(data)
    oa, counts = n["oa_counts"], n["counts"]
    selected, assessed = n["selected"], n["assessed"]
    a, b, total = counts["included"], n["new_oa"] + n["known"], n["total"]
    chart=Chart(402, 'Selection of papers for the KAIS survey')
    c=chart.c
    c.setSubject('Selection of papers, adapted from PRISMA 2020, Page et al., doi:10.1136/bmj.n71')
    ink,muted,blue,green,brown='#17232E','#364550','#2D4D68','#245343','#7A4930'
    light,bank,frame='#EEF3F6','#F2F6F3','#7990A1'
    def rect(x,y,w,h,fill,edge=None,lw=.55):
        c.setFillColor(HexColor(fill))
        if edge:
            c.setStrokeColor(HexColor(edge))
            c.setLineWidth(lw)
        c.rect(x,chart.h-y-h,w,h,stroke=bool(edge),fill=1)
    def label(x,y,txt,size=8.5,strong=False,col=ink,w=360,align='center'):
        actual=stringWidth(txt,'VeraBold' if strong else 'Vera',size)
        if actual>w:raise ValueError((txt,actual,w))
        chart.label(x,y,txt,size,strong,col,align)
    def edge(x,y,u,v,col=blue,size=.8):
        chart.line(x,y,u,v,col,size)
    def arrow(x,y,u,v,col=blue,dash=False):
        c.saveState()
        if dash:c.setDash(2.4,1.7)
        dx,dy=(1,0) if x<u else (0,1)
        edge(x,y,u-3.5*dx,v-3.5*dy,col)
        c.restoreState()
        p=c.beginPath()
        p.moveTo(u,chart.h-v)
        for k in (-1,1):
            p.lineTo(u-4.1*dx+k*2.15*dy,chart.h-v+4.1*dy+k*2.15*dx)
        p.close()
        c.setFillColor(HexColor(col))
        c.drawPath(p,stroke=0,fill=1)
    def rail(y,h,title):
        col=green if title=='Included' else blue
        rect(.5,y,17,h,bank if col==green else light)
        c.saveState()
        c.translate(9,chart.h-y-h/2)
        c.rotate(90)
        c.setFillColor(HexColor(col))
        c.setFont('VeraBold',8.4)
        c.drawCentredString(0,-2.8,title)
        c.restoreState()
    def box(x,y,w,heading,number,notes=(),side=False):
        color=brown if side else blue
        rect(x,y,w,49,'#FCF9F6' if side else '#FFFFFF','#B09A8C' if side else frame)
        label(x+w/2,y+9.4,heading,8.05,True,color if side else ink,w-3)
        label(x+w/2,y+(24 if len(notes)<2 else 22.3),f'{number:,}',11.7,True,color,w-4)
        for j,t in enumerate(notes):
            label(x+w/2,y+(38.3 if len(notes)==1 else 33.6+j*9.3),t,7.65,False,muted,w-3)
    left,mid,right=24,136,250
    lw,mw,rw=101,99,120
    xl,xm,xr=left+lw/2,mid+mw/2,right+rw/2
    edge(.5,1,370,1,ink,.88)
    label(4,11.8,'Publication window',8.7,True,ink,133,'left')
    label(367,11.8,'1 January 2019 to 30 June 2026',8.7,False,ink,213,'right')
    edge(.5,22,370,22,ink,.52)
    rail(28,75,'Identification')
    rail(115,110,'Screening')
    rail(237,60,'Eligibility')
    rail(306,94,'Included')
    for x,w,t in [(left,211,'Original collection'),(right,rw,'Additional sources')]:
        label(x+w/2,36,t,9.45,True,ink,w)
        edge(x,46,x+w,46,blue,.83)
    for y in (54,115,176,237):
        yy=y+(29 if y==237 else 24.5)
        arrow(left+lw+.2,yy,mid-.5,yy,brown)
        if y!=237:
            for x in (xl,xr):arrow(x,y+49.4,x,y+60.6)
    box(left,54,lw,'Records identified',n['exports']+n['manual'],[f"{n['exports']:,} from databases",f"{n['manual']} added manually"])
    box(mid,54,mw,'Duplicates',n['duplicates'],['Removed before','screening'],True)
    box(right,54,rw,'OpenAlex records',n['oa'],['Two title searches'])
    box(left,115,lw,'Records screened',n['screened'],['Titles and abstracts','where available'])
    box(mid,115,mw,'Records removed',n['screened']-selected,['Screened out','or merged'],True)
    box(right,115,rw,'After screening',n['eligible']+oa['unavailable'],[f"{oa['screened_out']} outside scope",f"{oa['linked_version']} related versions"])
    def stage(x,y,w,labels,count,accent=False):
        rect(x,y,w,49,'#FCF9F6' if accent else '#FFFFFF','#B09A8C' if accent else frame)
        for j,t in enumerate(labels):
            label(x+w/2,y+11+j*10.4,t,8.35,True,brown if accent else ink,w-3)
        label(x+w/2,y+37,f'{count:,}',12.8,True,brown if accent else blue,w-4)
    stage(left,176,lw,['Selected for','full-text review'],selected)
    stage(mid,176,mw,['No usable','full text'],counts['no_usable_full_text'],True)
    box(right,176,rw,'Full texts assessed',n['eligible'],[f"{oa['unavailable']} unavailable"])
    rect(left,237,lw,57,'#FFFFFF',frame)
    label(xl,250,'Full texts assessed',8.35,True,ink,lw-2)
    label(xl,261,'for eligibility',8.4,True,ink,lw-2)
    label(xl,279,str(assessed),13,True,blue,lw-5)
    rect(mid,237,mw,57,'#FCF9F6','#B09A8C')
    label(xm,247,'Not included',8.5,True,brown,mw-4)
    for j,(k,t) in enumerate([('excluded','excluded'),('linked_version','linked versions'),('unresolved','unresolved')]):
        label(xm,260+j*11.3,f'{counts[k]} {t}',8.12,False,ink,mw-4)
    rect(right,237,rw,57,'#FFFFFF',frame)
    label(xr,249,'New eligible papers',8.4,True,ink,rw-4)
    label(xr,265,str(n['new_oa']),12.8,True,blue,rw-4)
    label(xr,282,f"{n['overlap']} already counted",7.9,False,muted,rw-5)
    for x in (xl,xr):arrow(x,294.5,x,306.6,green)
    for x,w,count,note in [(left,211,a,'From the original collection'),
                            (right,rw,b,f"{n['new_oa']} plus {n['known']} known paper")]:
        rect(x,307,w,46,bank,green,.72)
        label(x+w/2,316,'Papers included',8.6,True,green,w-6)
        label(x+w/2,330,str(count),13,True,green,w-5)
        label(x+w/2,345,note,7.9,False,ink,w-5)
    for x in (129.5,xr):edge(x,353.3,x,361,green)
    edge(129.5,361,xr,361,green)
    arrow(197,361,197,370.5,green)
    rect(left,371,346,28,blue)
    label(197,385,f'Papers included in the survey   (n = {total})',10.7,True,'#FFFFFF',335)
    return chart.finish()


if __name__ == "__main__":
    main()
