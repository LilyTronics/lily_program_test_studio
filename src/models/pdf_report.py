"""
Create PDF report for work order result or serial number result.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.platypus import SimpleDocTemplate
from reportlab.platypus import Table

from src.models.serial_number_result import SerialNumberResult
from src.models.work_order_result import WorkOrderResult


class PdfReport(SimpleDocTemplate):

    _FONT = "Helvetica"
    _MARGIN = 30
    _H1_STYLE = ParagraphStyle("h1", fontName=f"{_FONT}-Bold", fontSize=22, spaceAfter=30)

    def __init__(self, result_object, output_filename):
        super().__init__(
            output_filename,
            leftMargin=self._MARGIN,
            rightMargin=self._MARGIN,
            topMargin=self._MARGIN,
            bottomMargin=self._MARGIN,
            pagesize=A4
        )
        self.title = "Test report"
        self._result_object = result_object
        self._result_type = None
        if isinstance(self._result_object, SerialNumberResult):
            self._result_type = "serial"
        if isinstance(self._result_object, WorkOrderResult):
            self._result_type = "work order"

    ###########
    # Private #
    ###########

    def _add_title(self):
        title = ""
        if self._result_type == "serial":
            title = self._result_object.get_serial_number()
        if self._result_type == "work order":
            title = self._result_object.get_work_order()
        self.title = f"Test report {self._result_type} {title}"
        return Paragraph(self.title, self._H1_STYLE)

    def _add_summary(self):
        table_data = [
            [k, str(v)] for k, v in self._result_object.get_summary().items()
        ]
        table = Table(table_data, hAlign="LEFT")
        return table

# # from reportlab.platypus import Table, TableStyle
# # from reportlab.lib import colors

# # table = Table(table_data, colWidths=[100, 200])

# # table.setStyle(TableStyle([
# #     ("GRID", (0, 0), (-1, -1), 1, colors.black),
# #     ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
# #     ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
# # ]))

# # # Calculate size
# # width, height = table.wrap(0, 0)

# # # Draw on canvas at x=50, y=700


    ##########
    # Public #
    ##########

    def generate(self):
        # self._add_title()
        # self._add_summary()
        # self.save()
        content = [
            self._add_title(),
            self._add_summary(),
        ]

        self.build(content)


if __name__ == "__main__":

    import time

    TEST_SERIAL = "SNR001"
    TEST_WO = "WO-TEST"
    PROCESS = "Test process"
    timestamp = time.time()

    sr = SerialNumberResult(TEST_SERIAL, TEST_WO, timestamp, PROCESS)
    wo = WorkOrderResult(TEST_WO, timestamp, PROCESS, 3)

    report = PdfReport(sr, "temp/report_serial.pdf")
    report.generate()

    report = PdfReport(wo, "temp/report_wo.pdf")
    report.generate()
