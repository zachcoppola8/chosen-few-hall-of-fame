"""Discover approved newspaper PDF files and produce readable PDF research packets.
Published editions are never rewritten. The catalog and research PDFs are generated for Pages.
"""
import json, re, pathlib, html, subprocess, shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
PAPERS=ROOT/'newspapers'
TITLES={
 ('2026',7):'Inaugural midseason edition',
 ('2026',9):'The Week Nine Reckoning',
 ('2026',10):'The Empire Strikes Back',
 ('2026',11):'The Streak Is Dead',
 ('2026',12):'Thanksgiving Fallout',
 ('2026',13):'Final Countdown Edition',
 ('2026',14):'Special Playoff Edition',
}
def catalog():
    editions={}
    for p in sorted(PAPERS.glob('**/*.pdf')):
        rel=p.relative_to(PAPERS).as_posix()
        m=re.fullmatch(r'(\d{4})/(?:week-(\d{1,2})|(inaugural))\.pdf',rel)
        if not m: m=re.fullmatch(r'(\d{4})-(?:week-(\d{1,2})|(inaugural))\.pdf',rel)
        if not m: continue
        y,week,inaugural=m.groups(); w=7 if inaugural and y=='2026' else int(week) if week else 0
        if not 0<=w<=18: continue
        # Do not silently overwrite a pre-existing official edition with an alternate path.
        k=(y,w)
        if k in editions:
            print(f'Additional PDF for {y} week {w} not indexed: {rel}'); continue
        cover=p.with_suffix('.jpg')
        if not cover.exists() and shutil.which('pdftoppm'):
            try: subprocess.run(['pdftoppm','-f','1','-l','1','-jpeg','-singlefile','-scale-to','600',str(p),str(p.with_suffix(''))],check=True,timeout=30,capture_output=True)
            except Exception as exc: print(f'Optional cover unavailable for {rel}: {exc}')
        editions[k]=dict(season=y,week=w,title=TITLES.get(k,'Inaugural edition' if inaugural else f'Week {w} edition'),label='Inaugural · through Week 7' if inaugural and w==7 else 'Inaugural' if inaugural else f'Week {w}',url='newspapers/'+rel,cover=cover.relative_to(ROOT).as_posix() if cover.exists() else None,size=p.stat().st_size)
    return sorted(editions.values(),key=lambda e:(e['season'],e['week']),reverse=True)
def build_pdf(src,dst):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
    styles=getSampleStyleSheet(); ink=colors.HexColor('#23252a'); gold=colors.HexColor('#856629')
    styles.add(ParagraphStyle(name='PacketTitle',fontName='Times-Bold',fontSize=25,leading=29,textColor=ink,spaceAfter=14))
    styles.add(ParagraphStyle(name='PacketH2',fontName='Helvetica-Bold',fontSize=15,leading=19,textColor=gold,spaceBefore=14,spaceAfter=5,keepWithNext=True))
    styles.add(ParagraphStyle(name='PacketH3',fontName='Helvetica-Bold',fontSize=11,leading=14,textColor=ink,spaceBefore=8,spaceAfter=4,keepWithNext=True))
    styles.add(ParagraphStyle(name='PacketBody',fontName='Helvetica',fontSize=9.5,leading=14,textColor=ink,spaceAfter=5,allowWidows=0,allowOrphans=0))
    styles.add(ParagraphStyle(name='PacketTable',fontName='Helvetica',fontSize=7.5,leading=10,textColor=ink))
    styles.add(ParagraphStyle(name='PacketTableHead',fontName='Helvetica-Bold',fontSize=7.5,leading=10,textColor=colors.white))
    def plain(t):return html.escape(t.replace('—','-').replace('–','-').replace('−','-').replace('’',"'").replace('“','"').replace('”','"'))
    story=[]; rows=[]
    def flush():
        nonlocal rows
        if not rows:return
        if len(rows)>1:
            n=len(rows[0]); widths=[34,66,53,53,53,49,55,51,42] if n==9 else [504/n]*n
            t=Table([[Paragraph(plain(c),styles['PacketTableHead' if i==0 else 'PacketTable']) for c in r] for i,r in enumerate(rows)],colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),ink),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f1e9')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6)]))
            story.append(t);story.append(Spacer(1,7))
        rows=[]
    for line in src.read_text(encoding='utf-8').splitlines():
        if line.startswith('|'):
            cells=[c.strip() for c in line.strip('|').split('|')]
            if all(re.fullmatch(r'[: -]+',c) for c in cells):continue
            if not rows or len(cells)==len(rows[0]):rows.append(cells)
            else:flush();story.append(Paragraph(plain(line),styles['PacketBody']))
            continue
        if not line.strip():continue
        flush()
        if line.startswith('# '):story.append(Paragraph(plain(line[2:]),styles['PacketTitle']))
        elif line.startswith('## '):story.append(Paragraph(plain(line[3:]),styles['PacketH2']))
        elif line.startswith('### '):story.append(Paragraph(plain(line[4:]),styles['PacketH3']))
        else:story.append(Paragraph(plain(line[2:] if line.startswith('- ') else line),styles['PacketBody'],bulletText='•' if line.startswith('- ') else None))
    flush()
    def decor(c,doc):
        c.saveState();c.setStrokeColor(gold);c.setLineWidth(.8);c.line(54,745,558,745);c.setFont('Helvetica-Bold',8);c.setFillColor(gold);c.drawString(54,754,'THE CHOSEN FEW TIMES');c.setFont('Helvetica',8);c.setFillColor(ink);c.drawRightString(558,754,'EDITORIAL DATA PACKET  /  NOT A PUBLISHED ISSUE');c.line(54,44,558,44);c.drawString(54,31,'Source: finalized league archive');c.drawRightString(558,31,f'Page {doc.page}');c.restoreState()
    doc=SimpleDocTemplate(str(dst),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=62,bottomMargin=60,title='Chosen Few Times - Editorial Data Packet')
    tmp=dst.with_suffix('.tmp.pdf')
    doc.filename=str(tmp)
    doc.build(story,onFirstPage=decor,onLaterPages=decor)
    tmp.replace(dst)
def main():
    editions=catalog(); paths=[]
    try: import reportlab
    except ImportError: print('Optional ReportLab package missing; text packets remain available.')
    else:
        for src in sorted((DATA/'newspaper').glob('**/*.md')):
            if src.name!='latest.md' and not re.fullmatch(r'week-\d\d\.md',src.name):continue
            dst=src.with_suffix('.pdf')
            try:
                build_pdf(src,dst); paths.append(dst.relative_to(ROOT).as_posix())
            except Exception as exc: print(f'Optional PDF generation failed for {src.name}: {exc}')
    DATA.mkdir(exist_ok=True)
    (DATA/'newspaper_catalog.json').write_text(json.dumps({'schema':1,'editions':editions,'packet_pdfs':paths},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'Published-edition catalog: {len(editions)} newspapers; {len(paths)} downloadable research PDFs')
if __name__=='__main__':main()
