#!/usr/bin/env python3
"""Build the free Schedule E rental expense tracker (.xlsx) for L-E1.
Lines follow the 2026 Schedule E (Form 1040) Part I, https://www.irs.gov/pub/irs-pdf/f1040se.pdf
and the instructions, https://www.irs.gov/instructions/i1040se (verified 2026-12-05).
usage: make_xlsx.py out.xlsx [--sample]   (--sample adds test rows, for formula checks only)"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L

out = sys.argv[1]
sample = '--sample' in sys.argv
NR = 2000  # transaction rows covered by formulas
GREEN = '1F4D3A'
hdr_font = Font(bold=True, color='FFFFFF'); hdr_fill = PatternFill('solid', fgColor=GREEN)
inp_fill = PatternFill('solid', fgColor='FFF7E0'); tot_fill = PatternFill('solid', fgColor='E8F3EC')
thin = Side(style='thin', color='BDB7AB'); box = Border(top=thin, bottom=thin, left=thin, right=thin)
wrap = Alignment(wrap_text=True, vertical='top')

LINES = [  # (label shown in dropdown, line number text, plain-language name)
 ('3 Rents received', '3', 'Rents received'),
 ('5 Advertising', '5', 'Advertising'),
 ('6 Auto and travel', '6', 'Auto and travel'),
 ('7 Cleaning and maintenance', '7', 'Cleaning and maintenance'),
 ('8 Commissions', '8', 'Commissions'),
 ('9 Insurance', '9', 'Insurance'),
 ('10 Legal and other professional fees', '10', 'Legal and other professional fees'),
 ('11 Management fees', '11', 'Management fees'),
 ('12 Mortgage interest paid to banks, etc.', '12', 'Mortgage interest paid to banks, etc.'),
 ('13a Interest: vehicle loan', '13a', 'Interest: vehicle loan'),
 ('13b Interest: other', '13b', 'Interest: other'),
 ('14 Repairs', '14', 'Repairs'),
 ('15 Supplies', '15', 'Supplies'),
 ('16 Taxes', '16', 'Taxes'),
 ('17 Utilities', '17', 'Utilities'),
 ('18 Depreciation expense or depletion', '18', 'Depreciation expense or depletion'),
 ('19 Other (list in Note)', '19', 'Other (list in Note)'),
]
CAPEX = 'Capital improvement (tracked here, not on lines 5-19)'
wb = Workbook()

# ---------- Start here ----------
ws = wb.active; ws.title = 'Start here'
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 3; ws.column_dimensions['B'].width = 96
rows = [
 ('Rental property income and expense tracker for Schedule E, tax year 2026', Font(bold=True, size=16, color=GREEN)),
 ('From Quiet Utilities (quietutilities.com). A plain spreadsheet. One .xlsx file, no macros. Tested in LibreOffice and Microsoft\'s Excel Online viewer. It is not Schedule E software, and it does not file anything.', None),
 ('', None),
 ('How to use it', Font(bold=True, size=12)),
 ('1. On the Properties sheet, type each property name (up to 10).', None),
 ('2. On the Transactions sheet, add one row per payment or rent received. Pick the property and the Schedule E line from the dropdowns. Type amounts as positive numbers.', None),
 ('3. Property totals adds up each line for each property. Schedule E summary shows one property (or all of them) in Schedule E line order, ready to compare with your tax software or give to your tax pro.', None),
 ('4. Repairs are deductible when you pay them, but improvements are generally capitalized and depreciated. If a payment is an improvement, pick the capital improvement choice so it stays out of lines 5-19. Check the IRS rule for your case.', None),
 ('5. Line 19 (Other) needs a list on your return. Describe each Line 19 item in the Note column.', None),
 ('6. Depreciation (line 18) is not a payment. Work it out separately (see the IRS Form 4562 instructions and Publication 527), then add one row per property for the yearly amount.', None),
 ('', None),
 ('Sources', Font(bold=True, size=12)),
 ('Line numbers and names: 2026 Schedule E (Form 1040), Part I, https://www.irs.gov/pub/irs-pdf/f1040se.pdf', None),
 ('Line-by-line rules: Instructions for Schedule E (Form 1040), https://www.irs.gov/instructions/i1040se', None),
 ('Rental expenses, repairs vs improvements, depreciation: IRS Publication 527, https://www.irs.gov/publications/p527', None),
 ('Last verified against those IRS pages: December 5, 2026. Line numbers can change when the IRS finalizes forms. Check the current IRS forms before you file.', None),
 ('Capacity: the Transactions sheet has formulas for up to 1,999 transaction rows (rows 2 to 2000). Rows below that are not counted in the totals.', None),
 ('Property names: avoid the characters * ? ~ and do not start a name with = < or >, because they can confuse the totals.', None),
 ('', None),
 ('Not tax advice. This template is general education. It cannot tell you what you may deduct. It does not prepare or file your return. Check with a tax professional about your situation.', Font(bold=True)),
 ('Your data stays in this file on your computer. Nothing here sends anything anywhere.', None),
]
for i, (t, f) in enumerate(rows, start=2):
    c = ws.cell(row=i, column=2, value=t); c.alignment = wrap
    if f: c.font = f
for i in range(2, 2 + len(rows)):
    n = len(str(ws.cell(row=i, column=2).value or ''))
    ws.row_dimensions[i].height = 18 * max(1, -(-n // 105))

# ---------- Lists ----------
ls = wb.create_sheet('Lists')
ls['A1'] = 'Schedule E line (dropdown values)'; ls['B1'] = 'Line'; ls['C1'] = 'Name'
for i, (lab, num, name) in enumerate(LINES, start=2):
    ls.cell(row=i, column=1, value=lab); ls.cell(row=i, column=2, value=num); ls.cell(row=i, column=3, value=name)
capex_row = len(LINES) + 2
ls.cell(row=capex_row, column=1, value=CAPEX)
ls.column_dimensions['A'].width = 52; ls.column_dimensions['C'].width = 40
for c in ls[1]: c.font = Font(bold=True)
LIST_RANGE = f"Lists!$A$2:$A${capex_row}"

# ---------- Properties ----------
pr = wb.create_sheet('Properties')
for j, h in enumerate(['Property name', 'Address or notes (optional)', 'Placed in service (optional)'], start=1):
    c = pr.cell(row=1, column=j, value=h); c.font = hdr_font; c.fill = hdr_fill
for r in range(2, 12):
    for j in range(1, 4):
        pr.cell(row=r, column=j).fill = inp_fill; pr.cell(row=r, column=j).border = box
    pr.cell(row=r, column=3).number_format = 'yyyy-mm-dd'
pr.column_dimensions['A'].width = 28; pr.column_dimensions['B'].width = 44; pr.column_dimensions['C'].width = 28
pr.freeze_panes = 'A2'
PROP_RANGE = 'Properties!$A$2:$A$11'

# ---------- Transactions ----------
tr = wb.create_sheet('Transactions')
for j, h in enumerate(['Date', 'Property', 'Description (who or what)', 'Schedule E line', 'Amount', 'Note (receipt, invoice, Line 19 detail)'], start=1):
    c = tr.cell(row=1, column=j, value=h); c.font = hdr_font; c.fill = hdr_fill; c.alignment = Alignment(wrap_text=True, vertical='center')
tr.row_dimensions[1].height = 32
for col, w in zip('ABCDEF', [12, 26, 34, 40, 14, 44]): tr.column_dimensions[col].width = w
for r in range(2, NR + 1):
    tr.cell(row=r, column=1).number_format = 'yyyy-mm-dd'
    tr.cell(row=r, column=5).number_format = '#,##0.00'
tr.freeze_panes = 'A2'
tr.auto_filter.ref = f'A1:F{NR}'
dv_prop = DataValidation(type='list', formula1=f'={PROP_RANGE}', allow_blank=True, showErrorMessage=True,
    errorTitle='Pick a property', error='Choose a name from the list on the Properties sheet.')
dv_line = DataValidation(type='list', formula1=f'={LIST_RANGE}', allow_blank=True, showErrorMessage=True,
    errorTitle='Pick a line', error='Choose a Schedule E line from the list.')
dv_amt = DataValidation(type='decimal', operator='between', formula1='-100000000', formula2='100000000', allow_blank=True,
    showErrorMessage=True, errorTitle='Number needed', error='Type the amount as a number, like 125.50.')
dv_date = DataValidation(type='date', operator='greaterThan', formula1='36526', allow_blank=True, showErrorMessage=True,
    errorTitle='Date needed', error='Type a date, like 2026-03-15.')
for dv, rng in ((dv_prop, f'B2:B{NR}'), (dv_line, f'D2:D{NR}'), (dv_amt, f'E2:E{NR}'), (dv_date, f'A2:A{NR}')):
    tr.add_data_validation(dv); dv.add(rng)

# ---------- Property totals ----------
pt = wb.create_sheet('Property totals')
pt['A1'] = 'Totals by Schedule E line and property'; pt['A1'].font = Font(bold=True, size=14, color=GREEN)
pt['A2'] = 'Line'; pt['B2'] = 'Name'
for k in range(10):
    col = 3 + k
    pt.cell(row=2, column=col, value=f'=IF(Properties!$A${2+k}="","",Properties!$A${2+k})')
pt.cell(row=2, column=13, value='All properties')
for c in pt[2]: c.font = hdr_font; c.fill = hdr_fill; c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
pt.row_dimensions[2].height = 34
E = f'Transactions!$E$2:$E${NR}'; B = f'Transactions!$B$2:$B${NR}'; D = f'Transactions!$D$2:$D${NR}'
r = 3; line_rows = {}
for lab, num, name in LINES:
    pt.cell(row=r, column=1, value=num); pt.cell(row=r, column=2, value=name)
    for k in range(10):
        col = L(3 + k)
        pt.cell(row=r, column=3 + k, value=f'=IF({col}$2="","",SUMIFS({E},{B},{col}$2,{D},"{lab}"))')
    pt.cell(row=r, column=13, value=f'=SUMIFS({E},{D},"{lab}")')
    line_rows[num] = r; r += 1
r20 = r
pt.cell(row=r20, column=1, value='20'); pt.cell(row=r20, column=2, value='Total expenses (lines 5 through 19)')
first_exp, last_exp = line_rows['5'], line_rows['19']
for k in range(11):
    col = L(3 + k)
    f = f'=SUM({col}{first_exp}:{col}{last_exp})'
    pt.cell(row=r20, column=3 + k, value=f if k == 10 else f'=IF({col}$2="","",SUM({col}{first_exp}:{col}{last_exp}))')
r21 = r20 + 1
pt.cell(row=r21, column=1, value='21'); pt.cell(row=r21, column=2, value='Line 3 minus line 20 (rental income or loss before limits)')
for k in range(11):
    col = L(3 + k)
    pt.cell(row=r21, column=3 + k, value=(f'={col}{line_rows["3"]}-{col}{r20}' if k == 10 else f'=IF({col}$2="","",{col}{line_rows["3"]}-{col}{r20})'))
rc = r21 + 1
pt.cell(row=rc, column=2, value='Capital improvements (not on lines 5-19)')
for k in range(10):
    col = L(3 + k)
    pt.cell(row=rc, column=3 + k, value=f'=IF({col}$2="","",SUMIFS({E},{B},{col}$2,{D},"{CAPEX}"))')
pt.cell(row=rc, column=13, value=f'=SUMIFS({E},{D},"{CAPEX}")')
for rr in (r20, r21):
    for cc in range(1, 14): pt.cell(row=rr, column=cc).font = Font(bold=True); pt.cell(row=rr, column=cc).fill = tot_fill
for rr in range(3, rc + 1):
    for cc in range(3, 14): pt.cell(row=rr, column=cc).number_format = '#,##0.00;[Red]-#,##0.00'
# unassigned check
rk = rc + 2
pt.cell(row=rk, column=2, value='Check: rows with an amount but no property or no line')
pt.cell(row=rk, column=13, value=f'=SUMPRODUCT(({E}<>"")*(({B}="")+({D}="")>0))')
pt.cell(row=rk, column=2).alignment = wrap
pt.cell(row=rk + 1, column=2, value='If the check is above zero, fill in the property or the line on those rows.')
pt.column_dimensions['A'].width = 7; pt.column_dimensions['B'].width = 46
for k in range(11): pt.column_dimensions[L(3 + k)].width = 14
pt.freeze_panes = 'C3'

# ---------- Schedule E summary ----------
sm = wb.create_sheet('Schedule E summary')
sm.sheet_view.showGridLines = False
sm['A1'] = 'Schedule E summary, tax year 2026'; sm['A1'].font = Font(bold=True, size=14, color=GREEN)
sm['A2'] = 'Property'; sm['A2'].font = Font(bold=True)
sm['B2'] = 'All properties'; sm['B2'].fill = inp_fill; sm['B2'].border = box
dv_sum = DataValidation(type='list', formula1=f'="All properties,"&TEXTJOIN(",",TRUE,{PROP_RANGE})', allow_blank=False)
# TEXTJOIN in a validation is not portable; use a helper list instead
hl = wb.create_sheet('Lists2'); hl['A1'] = 'All properties'
for k in range(10): hl.cell(row=2 + k, column=1, value=f'=IF(Properties!$A${2+k}="","",Properties!$A${2+k})')
dv_sum = DataValidation(type='list', formula1='=Lists2!$A$1:$A$11', allow_blank=False, showErrorMessage=True,
    errorTitle='Pick a property', error='Choose All properties or a name from your Properties sheet.')
sm.add_data_validation(dv_sum); dv_sum.add('B2')
sm['A3'] = 'Pick a property in the yellow cell. Amounts come from the Transactions sheet.'
sm['A3'].font = Font(italic=True, color='524D45')
for j, h in enumerate(['Line', 'Schedule E (Form 1040), Part I', 'Amount'], start=1):
    c = sm.cell(row=5, column=j, value=h); c.font = hdr_font; c.fill = hdr_fill
r = 6; srow = {}
for lab, num, name in LINES:
    sm.cell(row=r, column=1, value=num); sm.cell(row=r, column=2, value=name)
    sm.cell(row=r, column=3, value=f'=IF($B$2="All properties",SUMIFS({E},{D},"{lab}"),SUMIFS({E},{B},$B$2,{D},"{lab}"))')
    srow[num] = r; r += 1
sm.cell(row=r, column=1, value='20'); sm.cell(row=r, column=2, value='Total expenses (lines 5 through 19)')
sm.cell(row=r, column=3, value=f'=SUM(C{srow["5"]}:C{srow["19"]})'); s20 = r; r += 1
sm.cell(row=r, column=1, value='21'); sm.cell(row=r, column=2, value='Line 3 minus line 20 (before limits and other rules)')
sm.cell(row=r, column=3, value=f'=C{srow["3"]}-C{s20}'); s21 = r; r += 1
sm.cell(row=r, column=2, value='Capital improvements (not on lines 5-19)')
sm.cell(row=r, column=3, value=f'=IF($B$2="All properties",SUMIFS({E},{D},"{CAPEX}"),SUMIFS({E},{B},$B$2,{D},"{CAPEX}"))'); r += 2
for rr in (s20, s21):
    for cc in (1, 2, 3): sm.cell(row=rr, column=cc).font = Font(bold=True); sm.cell(row=rr, column=cc).fill = tot_fill
for rr in range(6, r): sm.cell(row=rr, column=3).number_format = '#,##0.00;[Red]-#,##0.00'
sm.cell(row=r, column=1, value='Not tax advice. Education only. Line numbers are from the 2026 Schedule E (Form 1040); check the current IRS form and instructions (irs.gov/instructions/i1040se). Last verified Dec 5, 2026.')
sm.cell(row=r, column=1).alignment = wrap; sm.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3); sm.row_dimensions[r].height = 48
sm.column_dimensions['A'].width = 9; sm.column_dimensions['B'].width = 56; sm.column_dimensions['C'].width = 18
sm.page_setup.orientation = 'portrait'; sm.page_setup.fitToWidth = 1; sm.page_setup.fitToHeight = 1
sm.sheet_properties.pageSetUpPr.fitToPage = True
sm.print_area = f'A1:C{r}'

# order sheets and hide helpers
wb._sheets = [wb['Start here'], wb['Properties'], wb['Transactions'], wb['Property totals'], wb['Schedule E summary'], wb['Lists'], wb['Lists2']]
wb['Lists'].sheet_state = 'hidden'; wb['Lists2'].sheet_state = 'hidden'
wb.properties.title = 'Rental property income and expense tracker for Schedule E, tax year 2026'
wb.properties.creator = 'Quiet Utilities'

if sample:
    wb['Properties']['A2'] = 'Elm St'; wb['Properties']['A3'] = 'Oak Ave'
    data = [('2026-01-05', 'Elm St', 'Rent Jan', '3 Rents received', 1500), ('2026-01-06', 'Oak Ave', 'Rent Jan', '3 Rents received', 1200),
            ('2026-02-01', 'Elm St', 'Insurance', '9 Insurance', 300), ('2026-02-02', 'Oak Ave', 'Faucet repair', '14 Repairs', 85.5),
            ('2026-02-03', 'Elm St', 'New roof', CAPEX, 9000), ('2026-02-04', 'Elm St', 'Mortgage interest', '12 Mortgage interest paid to banks, etc.', 700),
            ('2026-02-05', 'Oak Ave', 'Software', '19 Other (list in Note)', 40), ('2026-02-06', '', 'No property', '15 Supplies', 10)]
    import datetime
    for i, (d, p, desc, line, amt) in enumerate(data, start=2):
        tr.cell(row=i, column=1, value=datetime.date.fromisoformat(d)); tr.cell(row=i, column=2, value=p or None)
        tr.cell(row=i, column=3, value=desc); tr.cell(row=i, column=4, value=line); tr.cell(row=i, column=5, value=amt)
wb.save(out)
print('saved', out)
