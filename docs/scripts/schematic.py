import schemdraw
import schemdraw.elements as elm
schemdraw.config(fontsize=12)
def T(xy, s, halign='left'):
    elm.Label().at(xy).label(s, halign=halign, valign='center')
with schemdraw.Drawing(show=False) as d:
    d.config(unit=2.5)
    # --- IR sender, 5V ---
    elm.Vdd().at((0,0)).label('5V  (pin "5V" / "5Vin" / "VBUS")')
    elm.Line().right(2.5).at((0,0)); cn=d.here; elm.Dot()
    elm.Line().right(3); n1=d.here
    elm.Capacitor(polar=True).down().at(cn); elm.Ground()
    T((cn[0]-0.7,-1.25),'C1\n100–470 µF\nelectrolytic, + to 5V', halign='right')
    elm.LED().down().at(n1); T((n1[0]+1.2,-1.25),'D1  IR 940 nm')
    elm.LED().down(); T((n1[0]+1.2,-3.75),'D2  IR 940 nm')
    elm.Resistor().down(); T((n1[0]+0.6,-6.25),'R1\n10 Ω, 0.5 W')
    q = elm.BjtNpn(circle=True).right().anchor('collector')
    T((q.center[0]+0.9,q.center[1]),'Q1  S8050\nNPN')
    elm.Ground().at(q.emitter)
    elm.Line().left(1).at(q.base)
    elm.Resistor().left().label('R2  330 Ω', loc='top')
    elm.Line().left(1)
    elm.Dot(open=True).label('GPIO4', loc='left')
    # --- IR receiver, 3.3V ---
    x0 = n1[0] + 8
    elm.Vdd().at((x0,0)).label('3.3V  (pin "3V3")')
    elm.Line().right(2).at((x0,0)); c2n=d.here; elm.Dot()
    elm.Capacitor(polar=True).down(2.5).at(c2n); elm.Ground()
    T((c2n[0]-0.5,-1.25),'C2\n10 µF', halign='right')
    elm.Line().right(1.5).at(c2n); n3=d.here
    elm.Line().down(2).at(n3)
    elm.Line().right(1.2)
    u = elm.Ic(pins=[elm.IcPin(name='VCC', side='left', slot='2/2'),
                     elm.IcPin(name='GND', side='left', slot='1/2'),
                     elm.IcPin(name='OUT', side='right', slot='1/1')],
               size=(2.6,2.4), pinspacing=1.2, leadlen=0).right().anchor('VCC')
    elm.Line().left(1.2).at(u.GND); elm.Ground()
    elm.Line().right(1.2).at(u.OUT)
    elm.Dot(open=True).label('GPIO5', loc='right')
    T((u.center[0], u.center[1]-2.2), 'U1  IR receiver 38 kHz\nVS1838B / TSOP38238', halign='center')
    d.save('schematic.png', dpi=220)
