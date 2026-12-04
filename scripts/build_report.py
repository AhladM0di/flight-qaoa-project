"""Render the single-source report.md to a five-page PDF with typeset equations."""
from pathlib import Path
import re
import html
import hashlib
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.utils import ImageReader
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
TEMP=ROOT/'tmp'/'pdfs'
TEMP.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'output'/'pdf'/'flight_scheduling_report.pdf'
OUT.parent.mkdir(parents=True,exist_ok=True)
WIDTH=504
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Body',fontName='Times-Roman',fontSize=10.5,leading=13.1,spaceAfter=6))
styles.add(ParagraphStyle(name='Section',fontName='Helvetica-Bold',fontSize=12,leading=15,spaceBefore=8,spaceAfter=6,keepWithNext=True))
styles.add(ParagraphStyle(name='TitleReport',fontName='Helvetica-Bold',fontSize=19,leading=23,spaceAfter=8))
styles.add(ParagraphStyle(name='CaptionReport',fontName='Times-Italic',fontSize=9,leading=11,spaceAfter=7))
styles.add(ParagraphStyle(name='CellReport',fontName='Times-Roman',fontSize=9.3,leading=11.7))
styles.add(ParagraphStyle(name='CodeReport',fontName='Courier',fontSize=8.5,leading=10.5,spaceAfter=7))


def equation(value,size):
    value = re.sub(r'\\le(?![a-zA-Z])', r'\\leq', value).replace(r'\frac12', r'\frac{1}{2}')
    key=hashlib.sha256(f'{size}:{value}'.encode()).hexdigest()[:16]
    path=TEMP/f'equation-{key}.png'
    if not path.exists():
        math_to_image('$'+value+'$',str(path),prop=FontProperties(size=size),dpi=240,format='png',color='black')
    w,h=ImageReader(str(path)).getSize()
    return path,w*72/240,h*72/240


def inline(text):
    # Escape before introducing trusted formatting. Inline equations are local images.
    text=html.escape(text)
    text=re.sub(r'\$([^$]+)\$',lambda m: math_tag(html.unescape(m.group(1))),text)
    text=re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',text)
    text=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#164A73">\1</link>',text)
    text=text.replace('–','-').replace('—','-')
    return text


def math_tag(value):
    path,w,h=equation(value,10.3)
    return f'<img src="{path}" width="{w}" height="{h}" valign="middle"/>'


def footer(canvas,doc):
    canvas.saveState();canvas.setStrokeColor(colors.HexColor('#C5CBD1'))
    canvas.line(54,37,558,37)
    canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#4B5563'))
    canvas.drawString(54,25,'CS4134 | Flight departure scheduling with QAOA')
    canvas.drawRightString(558,25,f'{doc.page}')
    canvas.restoreState()


story=[]
lines=(ROOT/'report.md').read_text().splitlines();i=0
while i<len(lines):
    line=lines[i].strip();i+=1
    if not line: continue
    if line=='<!-- PAGEBREAK -->': story.append(PageBreak());continue
    if line.startswith('```'):
        block=[]
        while i<len(lines) and not lines[i].startswith('```'):
            block.append(lines[i]);i+=1
        i+=1;story.append(Preformatted('\n'.join(block),styles['CodeReport']));continue
    if line.startswith('$$') and line.endswith('$$'):
        path,w,h=equation(line[2:-2],12)
        scale=min(1,WIDTH/w)
        img=Image(str(path),width=w*scale,height=h*scale);img.hAlign='CENTER'
        story.extend([Spacer(1,3),img,Spacer(1,8)]);continue
    if line.startswith('!['):
        source=re.search(r'\]\(([^)]+)\)',line)[1]
        path=ROOT/source;w,h=ImageReader(str(path)).getSize()
        target_width=320 if 'conflict_graph' in source else 450 if 'convergence' in source else WIDTH
        img=Image(str(path),width=target_width,height=target_width*h/w)
        img.hAlign='CENTER';story.append(img);story.append(Spacer(1,4));continue
    if line.startswith('|'):
        table_lines=[line]
        while i<len(lines) and lines[i].strip().startswith('|'):
            table_lines.append(lines[i].strip());i+=1
        data=[]
        for row in table_lines:
            if re.fullmatch(r'[| :\-]+',row): continue
            data.append([Paragraph(inline(cell.strip()),styles['CellReport']) for cell in row.strip('|').split('|')])
        n=len(data[0]);widths=([150,354] if n==2 else [150,177,177] if n==3 else [190,110,102,102])
        table=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E7EEF4')),
                                   ('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#657787')),
                                   ('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#D9DDE1')),
                                   ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.extend([table,Spacer(1,7)]);continue
    if line.startswith('# '): story.append(Paragraph(inline(line[2:]),styles['TitleReport']));continue
    if line.startswith('## '): story.append(Paragraph(inline(line[3:]),styles['Section']));continue
    if line.startswith('### '): story.append(Paragraph(inline(line[4:]),styles['Section']));continue
    if line.startswith('*') and line.endswith('*'):
        story.append(Paragraph(inline(line[1:-1]),styles['CaptionReport']));continue
    paragraph=[line]
    while i<len(lines) and lines[i].strip():
        paragraph.append(lines[i].strip());i+=1
    story.append(Paragraph(inline(' '.join(paragraph)),styles['Body']))

doc=SimpleDocTemplate(str(OUT),pagesize=(612,792),leftMargin=54,rightMargin=54,topMargin=42,bottomMargin=48,
                      title='Flight Departure Scheduling Using QAOA',author='Ahlad Modi')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
pages=len(PdfReader(str(OUT)).pages)
print(f'Wrote {OUT} ({pages} pages)')
if pages!=5:
    raise SystemExit('Expected exactly five report pages; revise layout before delivery.')
