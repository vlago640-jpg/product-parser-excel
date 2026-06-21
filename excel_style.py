from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN_BORDER = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)

CHANGE_COLORS = {
    "Новый товар": "E2F0D9",
    "Товар пропал": "FCE4D6",
    "Цена изменилась": "FFF2CC",
    "Наличие изменилось": "DDEBF7",
}


def autofit_columns(ws):
    """
    Настраивает ширину колонок по содержимому.
    """

    for column_cells in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column_cells[0].column)

        for cell in column_cells:
            value = cell.value

            if value is None:
                continue

            value_length = len(str(value))

            if value_length > max_length:
                max_length = value_length

        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width


def style_header(ws):
    """
    Оформляет первую строку таблицы.
    """

    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    ws.row_dimensions[1].height = 24


def style_cells(ws):
    """
    Оформляет все ячейки таблицы.
    """

    for row in ws.iter_rows():
        for cell in row:
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def highlight_changes(ws):
    """
    Подсвечивает строки в отчёте изменений по типу изменения.
    """

    if ws.max_row < 2:
        return

    headers = [cell.value for cell in ws[1]]

    if "Тип изменения" not in headers:
        return

    change_type_col = headers.index("Тип изменения") + 1

    for row in range(2, ws.max_row + 1):
        change_type = ws.cell(row=row, column=change_type_col).value
        color = CHANGE_COLORS.get(change_type)

        if not color:
            continue

        fill = PatternFill("solid", fgColor=color)

        for col in range(1, ws.max_column + 1):
            ws.cell(row=row, column=col).fill = fill


def format_excel_file(filename):
    """
    Применяет оформление к Excel-файлу.
    """

    wb = load_workbook(filename)
    ws = wb.active

    style_header(ws)
    style_cells(ws)
    highlight_changes(ws)
    autofit_columns(ws)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    wb.save(filename)