"""Draw the IR blaster schematic.  Usage: python3 schematic.py [en|da]  (writes schematic.png / schematic-da.png)"""
import sys
import schemdraw
import schemdraw.elements as elm

LANG = sys.argv[1] if len(sys.argv) > 1 else 'en'
TXT = {
    'en': dict(c1='C1\n470 µF\nelectrolytic,\n+ to 5V', r='10 Ω\n0.5 W', leds='D1–D4: IR LED 940 nm\n2 strings of 2 in series',
               rx='U1  IR receiver 38 kHz\nVS1838B / TSOP38238', out='schematic.png'),
    'da': dict(c1='C1\n470 µF\nelko,\n+ mod 5V', r='10 Ω\n0,5 W', leds='D1–D4: IR-LED 940 nm\n2 strenge à 2 i serie',
               rx='U1  IR-modtager 38 kHz\nVS1838B / TSOP38238', out='schematic-da.png'),
}[LANG]

schemdraw.config(fontsize=12)
def T(xy, s, halign='left'):
    elm.Label().at(xy).label(s, halign=halign, valign='center')

with schemdraw.Drawing(show=False) as d:
    d.config(unit=2.5)
    # --- IR transmitter, 5V: two parallel strings of 2 LEDs + 10 ohm each ---
    elm.Vdd().at((0, 0)).label('5V  (pin "5V" / "5Vin" / "VBUS")')
    elm.Line().right(2.5).at((0, 0)); cn = d.here; elm.Dot()
    elm.Line().right(3.5); na = d.here; elm.Dot()
    elm.Line().right(4); nb = d.here
    elm.Capacitor(polar=True).down().at(cn); elm.Ground()
    T((cn[0] - 0.7, -1.25), TXT['c1'], halign='right')
    # string A
    elm.LED().down().at(na); T((na[0] + 1.1, -1.25), 'D1')
    elm.LED().down();        T((na[0] + 1.1, -3.75), 'D2')
    elm.Resistor().down();   T((na[0] + 0.6, -6.25), 'R1\n' + TXT['r'])
    ca = d.here
    # string B
    elm.LED().down().at(nb); T((nb[0] + 1.1, -1.25), 'D3')
    elm.LED().down();        T((nb[0] + 1.1, -3.75), 'D4')
    elm.Resistor().down();   T((nb[0] + 0.6, -6.25), 'R3\n' + TXT['r'])
    elm.Line().left(nb[0] - na[0]); elm.Dot().at(ca)
    T(((na[0] + nb[0]) / 2, 0.9), TXT['leds'], halign='center')
    # driver
    q = elm.BjtNpn(circle=True).right().at(ca).anchor('collector')
    T((q.center[0] + 0.9, q.center[1] - 0.3), 'Q1  S8050\nNPN')
    elm.Ground().at(q.emitter)
    elm.Line().left(1).at(q.base)
    elm.Resistor().left().label('R2  150 Ω', loc='top')
    elm.Line().left(1)
    elm.Dot(open=True).label('GPIO4', loc='left')
    # --- IR receiver, 3.3V ---
    x0 = nb[0] + 6
    elm.Vdd().at((x0, 0)).label('3.3V  (pin "3V3")')
    elm.Line().right(2).at((x0, 0)); c2n = d.here; elm.Dot()
    elm.Capacitor(polar=True).down(2.5).at(c2n); elm.Ground()
    T((c2n[0] - 0.5, -1.25), 'C2\n10 µF', halign='right')
    elm.Line().right(1.5).at(c2n); n3 = d.here
    elm.Line().down(2).at(n3)
    elm.Line().right(1.2)
    u = elm.Ic(pins=[elm.IcPin(name='VCC', side='left', slot='2/2'),
                     elm.IcPin(name='GND', side='left', slot='1/2'),
                     elm.IcPin(name='OUT', side='right', slot='1/1')],
               size=(2.6, 2.4), pinspacing=1.2, leadlen=0).right().anchor('VCC')
    elm.Line().left(1.2).at(u.GND); elm.Ground()
    elm.Line().right(1.2).at(u.OUT)
    elm.Dot(open=True).label('GPIO5', loc='right')
    T((u.center[0], u.center[1] - 2.2), TXT['rx'], halign='center')
    d.save(TXT['out'], dpi=220)
