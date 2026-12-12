from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, NextPageTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from PIL import Image as PI
F='/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('DV', F+'DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DVB', F+'DejaVuSans-Bold.ttf'))
addMapping('DV',0,0,'DV'); addMapping('DV',1,0,'DVB')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='DV',fontSize=10,leading=14)
H1=ParagraphStyle('h1',parent=B,fontName='DVB',fontSize=18,leading=22,spaceAfter=4)
H2=ParagraphStyle('h2',parent=B,fontName='DVB',fontSize=13,leading=17,spaceBefore=10,spaceAfter=4,keepWithNext=1)
S=ParagraphStyle('s',parent=B,fontSize=8.5,textColor=colors.grey)
NOTE=ParagraphStyle('n',parent=B,backColor=colors.HexColor('#FFF6DD'),borderPadding=6,borderColor=colors.HexColor('#E0C060'),borderWidth=0.5,spaceBefore=8,spaceAfter=8)
CODE=ParagraphStyle('c',parent=B,fontName='Courier',fontSize=9,leading=12,backColor=colors.HexColor('#F3F3F3'),borderPadding=6,spaceBefore=4,spaceAfter=6)
def img(p,w):
    a,b=PI.open(p).size; return Image(p,width=w,height=w*b/a)
def num(items): return [Paragraph(f'{i+1}. {x}',B) for i,x in enumerate(items)]
def bl(items): return [Paragraph('• '+x,B) for x in items]
st=[Paragraph('IR blaster med ESP32-S3',H1),
 Paragraph('Diagram og byggevejledning: 2 × 940 nm IR-LED i serie fra 5V, S8050-driver og IR-modtager',B),
 Paragraph('Version 3 · 12. december 2026 · 5V, LED’er i serie, 10 Ω, S8050, 330 Ω basismodstand',S), Spacer(1,6),
 Paragraph('1. Diagram',H2), img('schematic.png',258*mm),
 Paragraph('Alle GND-symboler er det samme punkt: ESP32-S3’s GND-pin. Senderen får 5V, modtageren får 3.3V.',S),
 NextPageTemplate('portrait'), PageBreak()]
st+=[Paragraph('2. Sådan virker det',H2), Paragraph(
 '<b>Sender:</b> Q1 (S8050) er en kontakt på minussiden. Når GPIO4 går højt, løber der ca. 7–8 mA gennem R2 (330 Ω) ind i basen, '
 'og transistoren leder helt. Så løber strømmen fra 5V gennem D1, D2 og R1 (10 Ω) til GND. Fordi LED’erne sidder i serie, '
 'løber den samme strøm gennem begge, og de lyser lige kraftigt. C1 leverer strømtoppene, så 5V-forsyningen ikke dykker.',B),
 Spacer(1,4), Paragraph(
 '<b>Modtager:</b> U1 er et færdigt 38 kHz-modul. Den fjerner selv bærebølgen og giver et rent digitalt signal på OUT, '
 'som ESP32’en læser på GPIO5. OUT er lav, når der modtages IR, derfor bruges <font face="Courier">inverted: true</font> i ESPHome. '
 'Modtageren skal have 3.3V (ikke 5V), så OUT-signalet passer til ESP32’ens indgange. C2 gør den mere stabil mod støj.',B)]
st+=[Paragraph('3. Beregning af strøm',H2)]
rows=[['','Værdi','Kommentar'],
 ['LED-strøm (top)','ca. 150–180 mA','(5 V − 2 × ca. 1,5 V − ca. 0,2 V) / 10 Ω. Ved 4,7 V fra USB ca. 150 mA.'],
 ['Gennemsnitsstrøm','ca. 30–60 mA','IR sendes som korte pulser på 38 kHz, så LED’erne er tændt en brøkdel af tiden.'],
 ['Effekt i R1 (top)','ca. 0,3 W','Gennemsnittet er meget lavere. 0,5 W giver god margin.'],
 ['Basisstrøm','ca. 7,6 mA','(3,3 V − 0,8 V) / 330 Ω. Godt under GPIO-grænsen og nok til at mætte S8050 helt.'],
 ['S8050','OK','Kan typisk tåle 500 mA (nogle varianter 1,5 A). Afsat effekt ved 180 mA er kun ca. 40 mW.'],
 ['IR-LED','OK pulset','5 mm 940 nm IR-LED’er tåler typisk 100 mA konstant og op til ca. 1 A i korte pulser.']]
t=Table([[Paragraph(c,B) for c in r] for r in rows],colWidths=[38*mm,30*mm,102*mm])
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EEF6')),('GRID',(0,0),(-1,-1),0.4,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP')]))
st+=[t, Paragraph('<b>Vigtigt:</b> Strømmen på ca. 180 mA er kun i orden, fordi IR sendes i pulser. Lad aldrig GPIO4 stå konstant højt, '
 'for så løber der ca. 180 mA konstant, og det er over den typiske grænse på 100 mA for LED’erne. ESPHome’s '
 '<font face="Courier">remote_transmitter</font> gør det rigtigt af sig selv, men pas på med egen kode, der sætter pinnen høj.',NOTE)]
st+=[Paragraph('4. Komponentliste',H2)]
rows=[['Ref.','Komponent','Værdi / type','Antal'],
 ['D1, D2','IR-LED, 5 mm','940 nm','2'],
 ['R1','Modstand (LED)','10 Ω, 0,5 W','1'],
 ['R2','Modstand (basis)','330 Ω, ¼ W','1'],
 ['Q1','NPN-transistor','S8050 (TO-92)','1'],
 ['C1','Elektrolytkondensator','100–470 µF, min. 10 V','1'],
 ['U1','IR-modtager, 3 ben','38 kHz, VS1838B eller TSOP38238 (eller færdigt breakout-modul)','1'],
 ['C2','Kondensator','10 µF, ved modtageren, min. 6,3 V','1'],
 ['–','ESP32-S3 devkit','pins: 5V/5Vin/VBUS, 3V3, GND, GPIO4, GPIO5','1']]
t=Table([[Paragraph(c,B) for c in r] for r in rows],colWidths=[18*mm,45*mm,93*mm,14*mm])
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EEF6')),('GRID',(0,0),(-1,-1),0.4,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP')]))
st.append(t)
st+=[Paragraph('5. Forbindelser trin for trin',H2)]
st+=num([
 'Træk en ledning fra ESP32’ens <b>5V</b>-pin (kan hedde 5V, 5Vin eller VBUS) til én plus-skinne, og fra <b>3V3</b> til en anden. Hold de to skinner tydeligt adskilt. Forbind <b>GND</b> til minus-skinnen.',
 'Tjek med multimeter, at 5V-pinnen viser ca. 4,7–5 V mod GND, når boardet sidder i USB.',
 'C1: <b>langt ben (+)</b> til 5V, benet ved den hvide stribe (−) til GND. Placér den tæt på LED’erne.',
 'D1: <b>langt ben (anode)</b> til 5V. Kort ben (katode) til det lange ben på D2.',
 'D2: kort ben (katode) til den ene ende af R1 (10 Ω).',
 'Den anden ende af R1 til <b>collector (C)</b> på Q1.',
 '<b>Emitter (E)</b> på Q1 til GND.',
 '<b>Basis (B)</b> på Q1 til R2 (330 Ω). Den anden ende af R2 til <b>GPIO4</b>.',
 'IR-modtager U1: <b>VCC</b> til <b>3V3</b> (ikke 5V), <b>GND</b> til GND og <b>OUT</b> til <b>GPIO5</b>.',
 'C2 (10 µF) mellem VCC og GND helt tæt på modtageren, langt ben (+) til VCC.',
 'Placér modtageren et stykke væk fra IR-LED’erne, så den ikke ser sine egne signaler.'])
st+=[Paragraph('6. Benrækkefølge',H2), Paragraph(
 '<b>S8050:</b> Hold den med den <b>flade side med tekst mod dig</b> og benene nedad. I TO-92-hus er rækkefølgen typisk <b>E – B – C</b> '
 'fra venstre mod højre. Tjek databladet for netop dit nummer, eller find basen med multimeterets diodetest: den leder '
 '(ca. 0,6–0,7 V) til begge de andre ben med rød probe på basen.',B), Spacer(1,4), Paragraph(
 '<b>IR-modtager:</b> Hold den med den <b>runde “kuppel” mod dig</b> og benene nedad. På VS1838B og TSOP38238 er rækkefølgen '
 'normalt <b>OUT – GND – VCC</b> fra venstre mod højre. Sidder den på et breakout-board, så følg mærkningen på boardet '
 '(ofte S/−/+). Byttes VCC og GND, kan modtageren gå i stykker.',B),
 Paragraph('<b>Fælles GND er vigtig.</b> Q1’s emitter, C1, C2, modtagerens GND og ESP32’ens GND skal alle være forbundet.',NOTE)]
st+=[Paragraph('7. Software (ESPHome)',H2),
 Paragraph('remote_transmitter:<br/>&nbsp;&nbsp;pin: GPIO4<br/>&nbsp;&nbsp;carrier_duty_percent: 50%<br/><br/>'
           'remote_receiver:<br/>&nbsp;&nbsp;pin:<br/>&nbsp;&nbsp;&nbsp;&nbsp;number: GPIO5<br/>&nbsp;&nbsp;&nbsp;&nbsp;inverted: true<br/>&nbsp;&nbsp;dump: all',CODE),
 Paragraph('Vil du skåne LED’erne lidt mere, kan <font face="Courier">carrier_duty_percent</font> sættes til 33%. Det sænker gennemsnitsstrømmen med kun lidt kortere rækkevidde.',B),
 Spacer(1,4), Paragraph('Sådan optager og genbruger du en kode:',B)]
st+=num([
 'Installér konfigurationen og åbn loggen for enheden i ESPHome.',
 'Ret fjernbetjeningen mod modtageren og tryk på knappen. Loggen viser fx <font face="Courier">Received NEC: address=0x..., command=0x...</font>',
 'Brug tallene i en knap eller et script med den tilsvarende handling, fx <font face="Courier">remote_transmitter.transmit_nec</font>.',
 'Når du har dine koder, kan <font face="Courier">dump: all</font> ændres til kun den protokol, du bruger (fx nec).'])
st+=[Paragraph('8. Hurtig test',H2)]
st+=bl(['Kig på IR-LED’erne gennem et mobilkamera, mens der sendes. De blinker lilla/hvidt.',
 'R1 må gerne blive en anelse lun ved meget sending, men Q1 og LED’erne skal ikke blive varme. Bliver Q1 varm, så tjek benrækkefølgen.',
 'Tryk på fjernbetjeningen mod U1. Koden skal dukke op i ESPHome-loggen.'])
L=landscape(A4)
def foot(c,d,ps):
    c.setFont('DV',8); c.setFillColor(colors.grey); c.drawRightString(ps[0]-18*mm,10*mm,f'IR blaster · side {d.page}')
doc=BaseDocTemplate('IR-blaster-diagram-da.pdf',pagesize=A4,title='IR blaster med ESP32-S3')
doc.addPageTemplates([
 PageTemplate('landscape',[Frame(18*mm,16*mm,L[0]-36*mm,L[1]-32*mm)],onPage=lambda c,d:(c.setPageSize(L),foot(c,d,L)),pagesize=L),
 PageTemplate('portrait',[Frame(20*mm,18*mm,A4[0]-40*mm,A4[1]-36*mm)],onPage=lambda c,d:(c.setPageSize(A4),foot(c,d,A4)),pagesize=A4)])
doc.build(st)
