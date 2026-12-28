"""Maakt de twee Word-bestanden bij het artikel over de kascommissie.

    python3 design/kascommissie/maak-word.py      (vraagt python-docx)

De tekst hoort gelijk te lopen met src/pages/kennisbank/kascommissie.astro: pas je daar de
checklist of het voorbeeldverslag aan, doe dat dan ook hier en maak de bestanden opnieuw.
"""
import datetime
import os
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

uit = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'documenten'))
GRIJS = RGBColor(0x5B, 0x64, 0x72)


def nieuw(titel, onderwerp):
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.2)
    s.top_margin = s.bottom_margin = Cm(2)
    n = d.styles['Normal']
    n.font.name, n.font.size = 'Calibri', Pt(11)
    n.element.rPr.append(taal('nl-NL'))
    n.paragraph_format.space_after = Pt(8)
    for naam, pt in (('Title', 22), ('Heading 1', 14)):
        st = d.styles[naam]
        st.font.name, st.font.size, st.font.bold = 'Calibri', Pt(pt), True
        st.font.color.rgb = RGBColor(0x1E, 0x24, 0x30)
        fonts = st.element.get_or_add_rPr().find(qn('w:rFonts'))
        if fonts is not None:
            for k in list(fonts.attrib):
                if 'Theme' in k:
                    del fonts.attrib[k]
            fonts.set(qn('w:hAnsi'), 'Calibri')
    p = d.core_properties
    p.title, p.subject, p.author, p.comments, p.language = titel, onderwerp, 'Sporten.app', '', 'nl-NL'
    p.last_modified_by = 'Sporten.app'
    p.created = p.modified = datetime.datetime(2026, 12, 29, 12)
    d.add_paragraph(titel, style='Title')
    v = s.footer.paragraphs[0].add_run('Voorbeeld van sporten.app/kennisbank/kascommissie. Pas het aan je eigen statuten aan.')
    v.font.size, v.font.color.rgb = Pt(8.5), GRIJS
    return d


def taal(code):
    e = OxmlElement('w:lang')
    e.set(qn('w:val'), code)
    return e


def tabel(d, koppen, breedtes, rijen):
    t = d.add_table(rows=1, cols=len(koppen), style='Table Grid')
    t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
    for c, k in zip(t.rows[0].cells, koppen):
        c.paragraphs[0].add_run(k).bold = True
        kleur = OxmlElement('w:shd')
        kleur.set(qn('w:val'), 'clear')
        kleur.set(qn('w:fill'), 'F1F2F4')
        c._tc.get_or_add_tcPr().append(kleur)
    kop = OxmlElement('w:tblHeader')
    kop.set(qn('w:val'), 'true')
    t.rows[0]._tr.get_or_add_trPr().append(kop)
    for rij in rijen:
        cellen = t.add_row().cells
        for c, w in zip(cellen, rij):
            if isinstance(w, tuple):
                c.paragraphs[0].add_run(w[0] + ' ').bold = True
                c.paragraphs[0].add_run(w[1])
            else:
                c.paragraphs[0].add_run(w)
        heel = OxmlElement('w:cantSplit')
        t.rows[-1]._tr.get_or_add_trPr().append(heel)
    for kolom, b in zip(t.columns, breedtes):
        kolom.width = Cm(b)
    for rij in t.rows:
        for c, b in zip(rij.cells, breedtes):
            c.width = Cm(b)
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.space_before = Pt(3)
    d.add_paragraph()


# ---- checklist
d = nieuw('Checklist kascommissie', 'Checklist voor de kascontrole van een vereniging')
d.add_paragraph('Vereniging: ______________________________     Boekjaar: ______________')
d.add_paragraph('Leden van de commissie: ________________________________________________')
d.add_paragraph('Datum van de controle: ______________')
d.add_heading('Vooraf opvragen', 1)
tabel(d, ['Stuk', 'Ontvangen'], [13.6, 3], [
    ('Verslag van de vorige kascommissie', '☐'),
    ('Statuten en huishoudelijk reglement (wat staat er over de kascommissie?)', '☐'),
    ('Grootboek, balans en staat van baten en lasten', '☐'),
    ('Begroting van dit boekjaar', '☐'),
    ('Bankafschriften van alle rekeningen, ook de spaarrekening', '☐'),
    ('Bonnen en facturen', '☐'),
])
d.add_heading('Controleren', 1)
tabel(d, ['Punt', 'Akkoord', 'Opmerking'], [9.6, 2, 5], [
    (('Vorig jaar.', 'Zijn de opmerkingen van de vorige kascommissie opgevolgd?'), '☐', ''),
    (('Steekproef.', 'Hoort bij elke gekozen boeking een bon, factuur of afschrift? Kloppen bedrag, datum en omschrijving?'), '☐', 'Aantal boekingen:'),
    (('Banksaldi.', 'Is het saldo in de administratie op de einddatum gelijk aan het afschrift, voor elke rekening?'), '☐', ''),
    (('Beginbalans.', 'Is de beginbalans gelijk aan de eindbalans van vorig jaar?'), '☐', ''),
    (('Kas.', 'Klopt het getelde contante geld met het saldo in de administratie?'), '☐', ''),
    (('Openstaande facturen.', 'Is duidelijk wat nog openstaat en waarom? Is er herinnerd?'), '☐', ''),
    (('Begroting.', 'Zijn grote verschillen met de begroting uitgelegd?'), '☐', ''),
    (('Contributie.', 'Past de opbrengst bij het aantal leden en de tarieven?'), '☐', ''),
    (('Vergoedingen aan vrijwilligers.', 'Ligt er een afspraak of afrekening bij? Blijven ze onder het maximum per maand en per jaar?'), '☐', ''),
    (('Nummering.', 'Lopen de nummers van boekingen en facturen door, zonder gaten?'), '☐', ''),
])
d.add_heading('Vragen voor de penningmeester', 1)
tabel(d, ['Vraag', 'Antwoord'], [8.3, 8.3], [('\n', ''), ('\n', ''), ('\n', '')])
d.add_heading('Afronden', 1)
for r in ('Openstaande vragen zijn besproken en beantwoord.', 'Het verslag is geschreven en door de commissie getekend.', 'Het verslag is op tijd ingeleverd voor de ledenvergadering.'):
    d.add_paragraph('☐  ' + r)
d.save(os.path.join(uit, 'checklist-kascommissie.docx'))

# ---- verslag
d = nieuw('Verslag van de kascommissie', 'Voorbeeldverslag van de kascommissie van een vereniging')
d.add_paragraph('Vereniging: [naam vereniging]\nBoekjaar: [jaar]')
d.add_heading('De controle', 1)
d.add_paragraph('De commissie bestond uit [naam] en [naam]. Wij controleerden de administratie op [datum], samen met de penningmeester, [naam].')
d.add_heading('Wat wij hebben gedaan', 1)
d.add_paragraph('Wij kregen het grootboek, de balans, de staat van baten en lasten, de begroting, de bankafschriften en de bonnen.')
d.add_paragraph('Wij namen [aantal] boekingen als steekproef en vonden bij elke boeking een bewijsstuk. De banksaldi per [datum] sluiten aan op de afschriften, en de beginbalans sluit aan op de eindbalans van vorig jaar.')
d.add_heading('Opmerkingen en aanbevelingen', 1)
d.add_paragraph('Wij hebben de volgende opmerkingen: [opmerking].')
d.add_paragraph('Wij adviseren het bestuur om [aanbeveling].')
d.add_heading('Advies aan de ledenvergadering', 1)
d.add_paragraph('Op grond van onze bevindingen adviseren wij de algemene ledenvergadering om het bestuur decharge te verlenen voor het gevoerde financiële beleid over [jaar].')
d.add_paragraph('[Plaats], [datum]')
t = d.add_table(rows=1, cols=2)
for c in t.rows[0].cells:
    c.paragraphs[0].add_run('\n\n______________________________\n[naam]')
d.save(os.path.join(uit, 'voorbeeldverslag-kascommissie.docx'))
