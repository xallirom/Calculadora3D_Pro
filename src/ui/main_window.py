import os
import datetime
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                             QPushButton, QGroupBox, QFormLayout, QComboBox, 
                             QDoubleSpinBox, QLabel, QFileDialog, QMessageBox, 
                             QSlider, QSpinBox)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon

from src.config_manager import ConfigManager
from src.calculations import CostCalculator
from src.ui.viewer_3d import Component3DViewer
from src.ui.dialogs import MaterialManagerDialog
from src.ui.pdf_editor import PDFEditorDialog
from src.utils import resource_path

from src.animations import UIAnimator

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculadora 3D Pro - Suite")
        self.resize(1380, 920)
        
        app_icon_path = resource_path("resources/icons/app_icon.png")
        if os.path.exists(app_icon_path):
            self.setWindowIcon(QIcon(app_icon_path))
        
        self.setWindowOpacity(0)
        UIAnimator.fade_in(self, duration=1000)
        
        self.load_stylesheet()
        self.cfg = ConfigManager()
        
        self.volume = 0.0
        self.area = 0.0
        self.filename = "Sin nombre"
        self.last_result = None
        self.is_loading = True

        self.init_ui()
        
        UIAnimator.slide_in_bottom(self.left_panel, duration=800, delay=100)
        
        self.is_loading = False
        self.refresh_ui_from_config()

    def load_stylesheet(self):
        try:
            with open(resource_path("resources/style.qss"), "r") as f:
                self.setStyleSheet(f.read())
        except: pass

    def get_icon(self, name):
        path = resource_path(f"resources/icons/{name}.png")
        if os.path.exists(path):
            return QIcon(path)
        return None

    def create_label(self, text, width=100):
        lbl = QLabel(text)
        lbl.setFixedWidth(width)
        lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lbl.setStyleSheet(f"margin-right: 10px; color: #CCCCCC; font-weight: 500;")
        return lbl

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        layout = QHBoxLayout(main_widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(30)

        self.left_panel = QWidget()
        self.left_panel.setFixedWidth(460)
        p_layout = QVBoxLayout(self.left_panel)
        p_layout.setSpacing(20)
        p_layout.setContentsMargins(0,0,0,0)

        L_WIDTH = 100 

        self.btn_load = QPushButton("  Cargar Modelo (STL/OBJ)")
        self.btn_load.setObjectName("PrimaryButton")
        self.btn_load.setMinimumHeight(55)
        self.btn_load.setCursor(Qt.CursorShape.PointingHandCursor)
        icon_load = self.get_icon("load")
        if icon_load: 
            self.btn_load.setIcon(icon_load)
            self.btn_load.setIconSize(QSize(22, 22))
        self.btn_load.clicked.connect(self.load_model)
        p_layout.addWidget(self.btn_load)

        g_mat = QGroupBox("Material y Propiedades")
        v_mat = QVBoxLayout()
        v_mat.setSpacing(12)
        v_mat.setContentsMargins(15, 25, 15, 15)
        
        row_mat = QHBoxLayout()
        row_mat.addWidget(self.create_label("Material:", L_WIDTH))
        self.cb_mat = QComboBox()
        self.cb_mat.setMinimumHeight(32)
        self.cb_mat.currentTextChanged.connect(self.on_mat_change)
        
        self.btn_cfg = QPushButton()
        self.btn_cfg.setObjectName("IconButton")
        self.btn_cfg.setFixedSize(32, 32)
        self.btn_cfg.setToolTip("Gestionar Materiales")
        icon_set = self.get_icon("settings")
        if icon_set: self.btn_cfg.setIcon(icon_set)
        else: self.btn_cfg.setText("⚙️")
        self.btn_cfg.clicked.connect(self.open_manager)
        row_mat.addWidget(self.cb_mat); row_mat.addWidget(self.btn_cfg)
        
        row_price = QHBoxLayout()
        row_price.addWidget(self.create_label("Precio:", L_WIDTH))
        self.sp_cost_kg = QDoubleSpinBox()
        self.sp_cost_kg.setSuffix(" €/kg"); self.sp_cost_kg.setRange(0, 9999); self.sp_cost_kg.setDecimals(2); self.sp_cost_kg.setMinimumHeight(32)
        self.sp_cost_kg.valueChanged.connect(self.update_live_cost)
        row_price.addWidget(self.sp_cost_kg)

        row_infill = QHBoxLayout()
        row_infill.addWidget(self.create_label("Relleno:", L_WIDTH))
        self.sl_infill = QSlider(Qt.Orientation.Horizontal)
        self.sl_infill.setRange(0, 100); self.sl_infill.setValue(100)
        self.sp_infill = QSpinBox()
        self.sp_infill.setSuffix("%"); self.sp_infill.setRange(0, 100); self.sp_infill.setFixedWidth(110); self.sp_infill.setMinimumHeight(32)
        self.sp_infill.setAlignment(Qt.AlignmentFlag.AlignCenter); self.sp_infill.setValue(100)
        
        self.sl_infill.valueChanged.connect(self.sp_infill.setValue)
        self.sp_infill.valueChanged.connect(self.sl_infill.setValue)
        self.sl_infill.valueChanged.connect(self.calc)
        row_infill.addWidget(self.sl_infill); row_infill.addWidget(self.sp_infill)

        v_mat.addLayout(row_mat); v_mat.addLayout(row_price); v_mat.addLayout(row_infill)
        g_mat.setLayout(v_mat)
        p_layout.addWidget(g_mat)

        g_mac = QGroupBox("Máquina y Electricidad")
        v_mac = QVBoxLayout()
        v_mac.setSpacing(12); v_mac.setContentsMargins(15, 25, 15, 15)
        
        r_time = QHBoxLayout(); r_time.addWidget(self.create_label("Tiempo Est.:", L_WIDTH))
        self.sp_hours = QDoubleSpinBox()
        self.sp_hours.setSuffix(" h"); self.sp_hours.setRange(0, 1000); self.sp_hours.setMinimumHeight(32)
        self.sp_hours.valueChanged.connect(self.calc)
        r_time.addWidget(self.sp_hours)
        
        r_amort = QHBoxLayout(); r_amort.addWidget(self.create_label("Amortización:", L_WIDTH))
        self.sp_hourly_rate = QDoubleSpinBox()
        self.sp_hourly_rate.setSuffix(" €/h"); self.sp_hourly_rate.setRange(0, 100); self.sp_hourly_rate.setMinimumHeight(32)
        self.sp_hourly_rate.setValue(self.cfg.get("machine_hourly_cost", 0.20))
        self.sp_hourly_rate.valueChanged.connect(self.calc)
        r_amort.addWidget(self.sp_hourly_rate)
        
        r_watt = QHBoxLayout(); r_watt.addWidget(self.create_label("Consumo:", L_WIDTH))
        self.sp_watts = QSpinBox()
        self.sp_watts.setSuffix(" W"); self.sp_watts.setRange(0, 5000); self.sp_watts.setMinimumHeight(32)
        self.sp_watts.setValue(self.cfg.get("printer_power_watts", 300))
        self.sp_watts.valueChanged.connect(self.calc)
        r_watt.addWidget(self.sp_watts)

        r_elec = QHBoxLayout(); r_elec.addWidget(self.create_label("Precio Luz:", L_WIDTH))
        self.sp_kwh_cost = QDoubleSpinBox()
        self.sp_kwh_cost.setSuffix(" €/kWh"); self.sp_kwh_cost.setDecimals(4); self.sp_kwh_cost.setRange(0, 5); self.sp_kwh_cost.setMinimumHeight(32)
        self.sp_kwh_cost.setValue(self.cfg.get("electricity_cost_kwh", 0.15))
        self.sp_kwh_cost.valueChanged.connect(self.calc)
        r_elec.addWidget(self.sp_kwh_cost)

        v_mac.addLayout(r_time); v_mac.addLayout(r_amort); v_mac.addLayout(r_watt); v_mac.addLayout(r_elec)
        g_mac.setLayout(v_mac)
        p_layout.addWidget(g_mac)

        g_ext = QGroupBox("Extras y Seguridad")
        v_ext = QVBoxLayout()
        v_ext.setSpacing(12); v_ext.setContentsMargins(15, 25, 15, 15)
        
        r_paint = QHBoxLayout(); r_paint.addWidget(self.create_label("Pintura:", L_WIDTH))
        self.sp_paint = QDoubleSpinBox()
        self.sp_paint.setSuffix(" €/cm²"); self.sp_paint.setDecimals(4); self.sp_paint.setRange(0, 100); self.sp_paint.setMinimumHeight(32)
        self.sp_paint.setValue(self.cfg.get("paint_cost_per_cm2", 0.02))
        self.sp_paint.valueChanged.connect(self.calc)
        r_paint.addWidget(self.sp_paint)
        
        r_base = QHBoxLayout(); r_base.addWidget(self.create_label("Tarifa Base:", L_WIDTH))
        self.sp_base = QDoubleSpinBox()
        self.sp_base.setPrefix("€ "); self.sp_base.setRange(0, 1000); self.sp_base.setMinimumHeight(32)
        self.sp_base.setValue(self.cfg.get("base_fee", 5.0))
        self.sp_base.valueChanged.connect(self.calc)
        r_base.addWidget(self.sp_base)
        
        r_extra = QHBoxLayout(); r_extra.addWidget(self.create_label("Extras:", L_WIDTH))
        self.sp_extra = QDoubleSpinBox()
        self.sp_extra.setPrefix("€ "); self.sp_extra.setRange(0, 1000); self.sp_extra.setMinimumHeight(32)
        self.sp_extra.setValue(self.cfg.get("additional_costs", 0.0))
        self.sp_extra.valueChanged.connect(self.calc)
        r_extra.addWidget(self.sp_extra)
        
        r_safe = QHBoxLayout(); r_safe.addWidget(self.create_label("Margen:", L_WIDTH))
        self.sp_safety = QSpinBox()
        self.sp_safety.setSuffix(" %"); self.sp_safety.setRange(0, 500); self.sp_safety.setMinimumHeight(32)
        self.sp_safety.setValue(self.cfg.get("safety_margin_percent", 10))
        self.sp_safety.valueChanged.connect(self.calc)
        r_safe.addWidget(self.sp_safety)

        v_ext.addLayout(r_paint); v_ext.addLayout(r_base); v_ext.addLayout(r_extra); v_ext.addLayout(r_safe)
        g_ext.setLayout(v_ext)
        p_layout.addWidget(g_ext)

        self.res_container = QWidget()
        v_res = QVBoxLayout(self.res_container)
        v_res.setSpacing(5); v_res.setContentsMargins(0, 10, 0, 10)
        
        self.lbl_stats = QLabel("Carga un modelo para comenzar")
        self.lbl_stats.setObjectName("StatLabel")
        self.lbl_stats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_total = QLabel("€ 0.00")
        self.lbl_total.setObjectName("TotalLabel")
        self.lbl_total.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        v_res.addWidget(self.lbl_stats); v_res.addWidget(self.lbl_total)
        p_layout.addWidget(self.res_container)

        h_btns = QHBoxLayout(); h_btns.setSpacing(15)
        
        self.btn_save = QPushButton(" Guardar Configuración")
        self.btn_save.setMinimumHeight(45); self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        icon_save = self.get_icon("save")
        if icon_save: self.btn_save.setIcon(icon_save)
        self.btn_save.clicked.connect(self.save_all)
        
        self.btn_pdf = QPushButton(" Generar PDF")
        self.btn_pdf.setMinimumHeight(45); self.btn_pdf.setCursor(Qt.CursorShape.PointingHandCursor)
        icon_pdf = self.get_icon("pdf")
        if icon_pdf: self.btn_pdf.setIcon(icon_pdf)
        self.btn_pdf.clicked.connect(self.open_pdf_editor)
        
        h_btns.addWidget(self.btn_save); h_btns.addWidget(self.btn_pdf)
        p_layout.addLayout(h_btns)
        p_layout.addStretch()
        layout.addWidget(self.left_panel)

        self.viewer = Component3DViewer()
        self.viewer.setStyleSheet("border-radius: 12px; border: 1px solid #333;")
        
        layout.addWidget(self.viewer)

    def refresh_ui_from_config(self):
        mats = self.cfg.get("materials")
        self.cb_mat.blockSignals(True)
        self.cb_mat.clear()
        self.cb_mat.addItems(sorted(mats.keys()))
        last = self.cfg.get("last_selected_material")
        if last in mats: self.cb_mat.setCurrentText(last)
        self.cb_mat.blockSignals(False)
        self.on_mat_change(self.cb_mat.currentText())

    def on_mat_change(self, text):
        if not text: return
        data = self.cfg.get("materials").get(text)
        if data:
            self.sp_cost_kg.blockSignals(True)
            self.sp_cost_kg.setValue(data['cost'])
            self.sp_cost_kg.blockSignals(False)
            self.cfg.set("last_selected_material", text)
            self.calc()

    def update_live_cost(self):
        if self.is_loading: return
        mat = self.cb_mat.currentText()
        new_cost = self.sp_cost_kg.value()
        mats = self.cfg.get("materials")
        if mat in mats: mats[mat]['cost'] = new_cost
        self.calc()

    def load_model(self):
        path, _ = QFileDialog.getOpenFileName(self, "Abrir Modelo", "", "3D Files (*.stl *.obj *.ply)")
        if path:
            self.filename = os.path.basename(path)
            data = self.viewer.load_file(path)
            if data:
                self.volume = data['volume']
                self.area = data['area']
                self.lbl_stats.setText(f"Vol: {self.volume:.2f} cm³  |  Área: {self.area:.2f} cm²")
                self.calc()
            else:
                QMessageBox.critical(self, "Error", "No se pudo leer la geometría del archivo.")

    def open_manager(self):
        dlg = MaterialManagerDialog(self.cfg.get("materials"), self)
        dlg.setStyleSheet(self.styleSheet())
        if dlg.exec():
            self.cfg.set("materials", dlg.get_data())
            self.cfg.save()
            self.refresh_ui_from_config()

    def calc(self):
        if self.is_loading: return
        
        mat_name = self.cb_mat.currentText()
        mat_data = self.cfg.get("materials").get(mat_name, {})
        infill_factor = self.sl_infill.value() / 100.0
        
        res = CostCalculator.calculate_budget(
            volume_cm3=self.volume,
            area_cm2=self.area,
            material_data=mat_data,
            infill_percentage=infill_factor,
            print_time_hours=self.sp_hours.value(),
            machine_hourly_rate=self.sp_hourly_rate.value(),
            watts=self.sp_watts.value(),
            electricity_cost=self.sp_kwh_cost.value(),
            paint_rate=self.sp_paint.value(),
            base_fee=self.sp_base.value(),
            extras=self.sp_extra.value(),
            safety_margin=self.sp_safety.value()
        )
        
        UIAnimator.pulse_color(self.lbl_total)

        self.last_result = res
        self.lbl_total.setText(f"€ {res['total_cost']:.2f}")

    def save_all(self):
        self.cfg.set("paint_cost_per_cm2", self.sp_paint.value())
        self.cfg.set("machine_hourly_cost", self.sp_hourly_rate.value())
        self.cfg.set("printer_power_watts", self.sp_watts.value())
        self.cfg.set("electricity_cost_kwh", self.sp_kwh_cost.value())
        self.cfg.set("safety_margin_percent", self.sp_safety.value())
        self.cfg.set("base_fee", self.sp_base.value())
        self.cfg.set("additional_costs", self.sp_extra.value())
        if self.cfg.save():
             QMessageBox.information(self, "Guardado", "Configuración guardada correctamente.")

    def open_pdf_editor(self):
        if not self.last_result:
            QMessageBox.warning(self, "Atención", "Calcula un presupuesto antes de generar el PDF.")
            return

        pdf_data = {
            "date": datetime.datetime.now().strftime("%d/%m/%Y"),
            "filename": self.filename,
            "material": self.cb_mat.currentText(),
            "infill": self.sl_infill.value(),
            "volume": f"{self.volume:.2f}",
            "time": f"{self.sp_hours.value():.2f}",
            "weight": f"{self.last_result['weight_g']:.2f}",
            "watts": self.sp_watts.value(),
            "cost_mat": f"{self.last_result['material_cost']:.2f}",
            "cost_mach": f"{self.last_result['machine_cost']:.2f}",
            "cost_elec": f"{self.last_result['energy_cost']:.2f}",
            "cost_paint": f"{self.last_result['paint_cost']:.2f}",
            "cost_base": f"{self.sp_base.value() + self.sp_extra.value():.2f}",
            "cost_safe": f"{self.last_result['safety_cost']:.2f}",
            "total": f"{self.last_result['total_cost']:.2f}"
        }

        editor = PDFEditorDialog(pdf_data, self.cfg, self)
        editor.setStyleSheet(self.styleSheet())
        editor.exec()