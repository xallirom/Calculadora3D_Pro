import os
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QColorDialog, QFileDialog, 
                             QTextBrowser, QGroupBox, QFormLayout, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtPrintSupport import QPrinter

from src.pdf_generator import PDFGenerator
from src.utils import resource_path

class PDFEditorDialog(QDialog):
    def __init__(self, calculation_data, config_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Editor y Vista Previa del Presupuesto")
        self.resize(1100, 800)
        self.data = calculation_data
        self.cfg = config_manager
        
        self.pdf_settings = {
            "pdf_company_name": self.cfg.get("pdf_company_name", "Mi Empresa 3D"),
            "pdf_footer_text": self.cfg.get("pdf_footer_text", "Gracias por su confianza."),
            "pdf_accent_color": self.cfg.get("pdf_accent_color", "#0A84FF"),
            "pdf_logo_path": self.cfg.get("pdf_logo_path", "")
        }

        self.init_ui()
        self.update_preview()

    def init_ui(self):
        layout = QHBoxLayout(self)

        left_panel = QGroupBox("Personalización")
        left_panel.setFixedWidth(350)
        form = QFormLayout()
        
        self.inp_company = QLineEdit(self.pdf_settings["pdf_company_name"])
        self.inp_company.textChanged.connect(lambda: self.update_setting("pdf_company_name", self.inp_company.text()))
        
        self.inp_footer = QLineEdit(self.pdf_settings["pdf_footer_text"])
        self.inp_footer.textChanged.connect(lambda: self.update_setting("pdf_footer_text", self.inp_footer.text()))
        
        self.btn_color = QPushButton("🎨 Cambiar Color")
        self.btn_color.setStyleSheet(f"background-color: {self.pdf_settings['pdf_accent_color']}; color: white;")
        self.btn_color.clicked.connect(self.choose_color)

        self.btn_logo = QPushButton("🖼️ Seleccionar Logo")
        self.btn_logo.clicked.connect(self.choose_logo)
        self.lbl_logo_status = QLabel("Logo: " + ("Cargado" if self.pdf_settings['pdf_logo_path'] else "Por defecto"))
        self.lbl_logo_status.setStyleSheet("font-size: 10px; color: gray;")

        form.addRow("Empresa:", self.inp_company)
        form.addRow("Pie de Pág:", self.inp_footer)
        form.addRow("Color:", self.btn_color)
        form.addRow("Marca:", self.btn_logo)
        form.addRow("", self.lbl_logo_status)
        
        left_panel.setLayout(form)
        
        action_layout = QVBoxLayout()
        action_layout.addWidget(left_panel)
        action_layout.addStretch()
        
        self.btn_export = QPushButton("📄 EXPORTAR PDF")
        self.btn_export.setObjectName("PrimaryButton")
        self.btn_export.setMinimumHeight(50)
        self.btn_export.clicked.connect(self.export_pdf)
        
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.clicked.connect(self.reject)
        
        action_layout.addWidget(self.btn_export)
        action_layout.addWidget(self.btn_cancel)

        self.preview = QTextBrowser()
        self.preview.setStyleSheet("border: 1px solid #444; background-color: white;")
        layout.addLayout(action_layout, 1)
        layout.addWidget(self.preview, 3)

    def update_setting(self, key, value):
        self.pdf_settings[key] = value
        self.update_preview()

    def choose_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            hex_color = color.name()
            self.pdf_settings["pdf_accent_color"] = hex_color
            self.btn_color.setStyleSheet(f"background-color: {hex_color}; color: white;")
            self.update_preview()

    def choose_logo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Seleccionar Logo", "", "Images (*.png *.jpg)")
        if path:
            self.pdf_settings["pdf_logo_path"] = path
            self.lbl_logo_status.setText("Logo: Personalizado")
            self.update_preview()

    def update_preview(self):
        html = PDFGenerator.create_html(self.data, self.pdf_settings)
        self.preview.setHtml(html)

    def export_pdf(self):
        for k, v in self.pdf_settings.items():
            self.cfg.set(k, v)
        self.cfg.save()

        file_path, _ = QFileDialog.getSaveFileName(self, "Guardar PDF", "Presupuesto.pdf", "PDF Files (*.pdf)")
        if file_path:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(file_path)
            
            self.preview.print(printer)
            QMessageBox.information(self, "Éxito", f"Guardado en: {file_path}")
            self.accept()