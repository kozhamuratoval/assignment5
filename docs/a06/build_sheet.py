import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

cases = list(csv.DictReader(open('/home/claude/expense-tracker/docs/a06/test-cases.csv')))
wb = Workbook()
ws = wb.active; ws.title = "Budget check"
cat = wb.create_sheet("Categories")
cat.append(["category"])
for c in ["food", "transport", "rent", "fun", "other"]:
    cat.append([c])

hdr = ["Test ID", "Category", "Spent", "Limit", "Result (formula)", "Expected", "Pass/Fail"]
ws.append(hdr)
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864")
AMT = '"^[0-9]{1,7}(\\.[0-9]{1,2})?$"'
DS = 'MID(TEXT(1/2,"0.0"),2,1)'   # this spreadsheet's decimal separator ("." or ",")
def f(r):
    B, C, D = f"B{r}", f"TRIM(C{r})", f"TRIM(D{r})"
    s, l = f"VALUE(SUBSTITUTE({C},\".\",{DS}))", f"VALUE(SUBSTITUTE({D},\".\",{DS}))"
    def txt(x, fmt):  # format, then force "." as decimal point whatever the locale
        return f'SUBSTITUTE(TEXT({x},"{fmt}"),{DS},".")'
    return ("=IF(" + B + "=\"\",\"\","
        f"IF(COUNTIF(Categories!$A$2:$A$6,LOWER(TRIM({B})))=0,\"error: unknown category: \"&LOWER(TRIM({B})),"
        f"IF(NOT(REGEXMATCH({C},{AMT})),\"error: spent must be a number >= 0 with at most 2 decimals\","
        f"IF(OR(NOT(REGEXMATCH({D},{AMT})),IFERROR({l},0)<=0),\"error: limit must be a number > 0 with at most 2 decimals\","
        f"IF(OR({s}>1000000,{l}>1000000),\"error: value too large (max 1000000)\","
        f"LOWER(TRIM({B}))&\": \"&{txt(f'ROUND({s}/{l}*100,1)','0.0')}&\"% used, \"&{txt(f'ROUND({l}-{s},2)','0.00')}&\" remaining - \"&"
        f"IF({s}/{l}<0.8,\"OK\",IF({s}/{l}<=1,\"WARNING\",\"OVER\")))))))")
rows = []
for c in cases:
    reps = ["a", "b", "c"] if c["id"] == "TC15" else [""]
    for rep in reps:
        rows.append([c["id"] + rep, c["category"], c["spent"], c["limit"], c["expected"]])
last = 1 + len(rows) + 10  # 10 empty rows for the user to try own inputs
for i, (tid, cg, sp, lm, exp) in enumerate(rows, start=2):
    ws.cell(i, 1, tid); ws.cell(i, 2, cg); ws.cell(i, 3, sp); ws.cell(i, 4, lm)
    ws.cell(i, 6, exp)
for r in range(2, last + 1):
    ws.cell(r, 5, f(r))
    ws.cell(r, 7, f'=IF(F{r}="","",IF(E{r}=F{r},"PASS","FAIL"))')
    for col in (3, 4):
        ws.cell(r, col).number_format = "@"   # keep typed amounts as text so 1e3 is not auto-converted
dv = DataValidation(type="list", formula1="=Categories!$A$2:$A$6", allow_blank=True,
                    errorStyle="warning", showErrorMessage=True,
                    error="Pick a category from the list", errorTitle="Category")
ws.add_data_validation(dv); dv.add(f"B2:B{last}")
rng = f"E2:E{last}"
ws.conditional_formatting.add(rng, FormulaRule(formula=['RIGHT(E2,4)="OVER"'], fill=PatternFill("solid", fgColor="F4CCCC")))
ws.conditional_formatting.add(rng, FormulaRule(formula=['RIGHT(E2,7)="WARNING"'], fill=PatternFill("solid", fgColor="FFF2CC")))
ws.conditional_formatting.add(rng, FormulaRule(formula=['RIGHT(E2,2)="OK"'], fill=PatternFill("solid", fgColor="D9EAD3")))
ws.conditional_formatting.add(rng, FormulaRule(formula=['LEFT(E2,6)="error:"'], fill=PatternFill("solid", fgColor="EFEFEF")))
ws.conditional_formatting.add(f"G2:G{last}", FormulaRule(formula=['G2="FAIL"'], font=Font(color="CC0000", bold=True)))
for col, w in zip("ABCDEFG", [9, 13, 9, 10, 52, 52, 10]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"
ws.cell(last + 2, 1, "How to use: type a category (dropdown), spent and limit in an empty row; the Result column applies the same rules as the Python CLI.").font = Font(italic=True)
ws.cell(last + 3, 1, f'Summary: =COUNTIF(G2:G{last},"PASS")&" PASS / "&COUNTIF(G2:G{last},"FAIL")&" FAIL"')
ws.cell(last + 3, 1).value = f'=COUNTIF(G2:G{last},"PASS")&" PASS / "&COUNTIF(G2:G{last},"FAIL")&" FAIL"'
wb.save("Budget_check_lowcode.xlsx")
print(len(rows), "case rows; last row", last, "; summary cell A%d" % (last + 3))
