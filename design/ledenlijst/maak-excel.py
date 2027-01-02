"""Maakt de gratis ledenlijst bij het artikel over ledenadministratie in Excel.

    python3 design/ledenlijst/maak-excel.py      (vraagt openpyxl en LibreOffice)

LibreOffice rekent de formules na en print de uitkomst, als controle.
De kolommen horen gelijk te lopen met de tabel in
src/pages/kennisbank/ledenadministratie-excel.astro. De leden in het voorbeeld zijn verzonnen.
"""
import datetime as dt
import os
import subprocess
import tempfile

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

DOEL = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'documenten', 'ledenlijst-vereniging.xlsx'))
LAATSTE = 1000  # tot deze rij werken de keuzelijsten en de tellingen
ROOD = 'B12F0D'

KOLOMMEN = [
    ('Lidnummer', 11), ('Voornaam', 14), ('Tussenvoegsel', 14), ('Achternaam', 18), ('Geboortedatum', 15),
    ('Straat', 20), ('Huisnummer', 12), ('Postcode', 11), ('Plaats', 16), ('E-mail', 32), ('Telefoon', 15),
    ('Lidsoort', 14), ('Lid sinds', 13), ('Opgezegd per', 14), ('Bondsnummer', 14), ("Toestemming foto's", 20),
    ('Ouder of verzorger', 22), ('Opmerking', 30),
]
LIDSOORTEN = ['Lid', 'Jeugdlid', 'Proeflid', 'Donateur', 'Erelid']
d = dt.date
LEDEN = [
    [1, 'Sanne', 'de', 'Boer', d(1988, 4, 12), 'Kadeweg', '8', '1234 AB', 'Waterdam', 'sanne@voorbeeld.example', '0600000001', 'Lid', d(2019, 9, 1), None, None, 'Ja', None, 'Voorbeeld, haal deze rij weg'],
    [2, 'Milan', None, 'Jansen', d(2014, 11, 3), 'Dorpsstraat', '21a', '1234 CD', 'Waterdam', 'ouder@voorbeeld.example', '0600000002', 'Jeugdlid', d(2024, 9, 1), None, None, 'Nee', 'Petra Jansen', 'Voorbeeld, haal deze rij weg'],
    [3, 'Karel', 'van', 'Dijk', d(1959, 2, 27), 'Molenpad', '3', '1234 EF', 'Waterdam', 'karel@voorbeeld.example', '0600000003', 'Donateur', d(2015, 1, 1), d(2026, 12, 31), None, 'Ja', None, 'Voorbeeld, haal deze rij weg'],
]

wb = Workbook()
ws = wb.active
ws.title = 'Leden'
ws.append([k for k, _ in KOLOMMEN])
for lid in LEDEN:
    ws.append(lid)
letter = {k: ws.cell(1, i + 1).column_letter for i, (k, _) in enumerate(KOLOMMEN)}
for k, breedte in KOLOMMEN:
    ws.column_dimensions[letter[k]].width = breedte
for k in ('Geboortedatum', 'Lid sinds', 'Opgezegd per'):
    for r in range(2, LAATSTE + 1):
        ws[f'{letter[k]}{r}'].number_format = 'dd-mm-yyyy'
for lidrij in ws.iter_rows(min_row=2, max_row=LAATSTE):
    for cel in lidrij:
        cel.alignment = Alignment(horizontal='left')
# Tekst, anders valt de eerste nul weg
for k in ('Huisnummer', 'Telefoon', 'Bondsnummer'):
    for r in range(2, LAATSTE + 1):
        ws[f'{letter[k]}{r}'].number_format = '@'
ws.freeze_panes = 'E2'
ws.row_dimensions[1].height = 22
for cel in ws[1]:  # ook zelf kleuren: niet elk programma kent de tabelstijl van Excel
    cel.font = Font(name='Calibri', bold=True, color='FFFFFF')
    cel.fill = PatternFill('solid', fgColor=ROOD)
    cel.alignment = Alignment(vertical='center')

tabel = Table(displayName='Leden', ref=f'A1:{letter["Opmerking"]}{len(LEDEN) + 1}')
tabel.tableStyleInfo = TableStyleInfo(name='TableStyleMedium3', showRowStripes=True)
ws.add_table(tabel)


def regel(kolom, dv):
    ws.add_data_validation(dv)
    dv.add(f'{letter[kolom]}2:{letter[kolom]}{LAATSTE}')


regel('Lidsoort', DataValidation(type='list', formula1='Overzicht!$A$5:$A$14', allow_blank=True, showErrorMessage=True,
                                 errorTitle='Lidsoort', error='Kies een lidsoort uit de lijst. Een nieuwe zet je op het blad Overzicht.'))
regel("Toestemming foto's", DataValidation(type='list', formula1='"Ja,Nee"', allow_blank=True))
for k in ('Geboortedatum', 'Lid sinds', 'Opgezegd per'):
    regel(k, DataValidation(type='date', operator='greaterThan', formula1='1', allow_blank=True, showErrorMessage=True,
                            errorTitle='Datum', error='Vul een datum in, bijvoorbeeld 31-12-2026.'))

ov = wb.create_sheet('Overzicht')
ov.column_dimensions['A'].width = 34
ov.column_dimensions['B'].width = 14
ov['A1'] = 'Leden per lidsoort'
ov['A1'].font = Font(name='Calibri', bold=True, size=14)
ov['A2'] = 'Geteld op vandaag: wie is opgezegd, telt mee tot en met de einddatum. Lidsoorten pas je hieronder aan.'
ov['A4'], ov['B4'] = 'Lidsoort', 'Aantal'
bereik = lambda k: f'Leden!${letter[k]}$2:${letter[k]}${LAATSTE}'
L, E = bereik('Lidsoort'), bereik('Opgezegd per')
for i in range(10):
    r = 5 + i
    if i < len(LIDSOORTEN):
        ov[f'A{r}'] = LIDSOORTEN[i]
    ov[f'B{r}'] = f'=IF(A{r}="","",COUNTIFS({L},A{r},{E},"")+COUNTIFS({L},A{r},{E},">="&TODAY()))'
ov['A15'], ov['B15'] = 'Totaal', '=SUM(B5:B14)'
ov['A17'] = 'Nog na te lopen'
ov['A17'].font = Font(name='Calibri', bold=True, size=14)
N = bereik('Achternaam')
ov['A18'], ov['B18'] = 'Leden zonder e-mailadres', f'=COUNTIFS({N},"<>",{bereik("E-mail")},"")'
ov['A19'], ov['B19'] = 'Leden zonder geboortedatum', f'=COUNTIFS({N},"<>",{bereik("Geboortedatum")},"")'
ov['A20'], ov['B20'] = 'Langer dan twee jaar geleden gestopt', f'=COUNTIFS({E},"<"&EDATE(TODAY(),-24),{E},"<>")'
for c in ('A4', 'B4'):
    ov[c].font = Font(name='Calibri', bold=True, color='FFFFFF')
    ov[c].fill = PatternFill('solid', fgColor=ROOD)
for c in ('A15', 'B15'):
    ov[c].font = Font(name='Calibri', bold=True)

ui = wb.create_sheet('Uitleg')
ui.column_dimensions['A'].width = 100
for t in [
    'Ledenlijst voor je vereniging',
    'Haal eerst de drie voorbeeldrijen op het blad Leden weg. Ze zijn verzonnen.',
    'Zet elk lid op een eigen rij, ook kinderen uit hetzelfde gezin.',
    'Stopt iemand, vul dan "Opgezegd per" in. Haal de rij pas weg als je de gegevens niet meer nodig hebt.',
    'Lidsoorten voeg je toe op het blad Overzicht. Ze komen daarna in de keuzelijst op het blad Leden.',
    'Zet geen burgerservicenummer, medische gegevens of kopie van een identiteitsbewijs in deze lijst.',
    'Beveilig het bestand met een wachtwoord (Bestand, Info, Werkmap beveiligen, Versleutelen met wachtwoord) en mail het niet rond.',
    'Spreek af wie de lijst bijwerkt. Er is één versie, op één plek.',
    'Meer uitleg: https://sporten.app/kennisbank/ledenadministratie-excel/',
]:
    ui.append([t])
    ui.cell(ui.max_row, 1).alignment = Alignment(wrap_text=True, vertical='top')
ui['A1'].font = Font(name='Calibri', bold=True, size=14)

for blad in wb:
    blad.page_setup.orientation, blad.page_setup.paperSize, blad.page_setup.fitToHeight = 'landscape', 9, 0
    blad.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_title_rows = '1:1'
wb.properties.creator, wb.properties.title = 'Sporten.app', 'Ledenlijst voor je vereniging'
wb.save(DOEL)

# Nalopen: LibreOffice moet de formules zonder fouten kunnen uitrekenen.
with tempfile.TemporaryDirectory() as map_:
    subprocess.run(['soffice', '--headless', '--convert-to', 'xlsx', '--outdir', map_, DOEL], check=True, capture_output=True)
    uit = load_workbook(os.path.join(map_, os.path.basename(DOEL)), data_only=True)['Overzicht']
    for r in range(5, 21):
        if uit[f'A{r}'].value:
            print(uit[f'A{r}'].value, uit[f'B{r}'].value)
print(os.path.getsize(DOEL), 'bytes')
