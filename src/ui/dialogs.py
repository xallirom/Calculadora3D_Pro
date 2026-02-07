from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QListWidget, 
                             QGroupBox, QFormLayout, QLineEdit, QDoubleSpinBox, 
                             QDialogButtonBox, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt

class MaterialManagerDialog(QDialog):
    def __init__(self, current_materials, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gestor de Materiales")
        self.resize(700, 450)
        self.materials = current_materials.copy()
        self.selected_key = None
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        
        left_layout = QVBoxLayout()
        self.list_widget = QListWidget()
        self.list_widget.addItems(sorted(self.materials.keys()))
        self.list_widget.currentItemChanged.connect(self.on_select)
        
        btn_box = QHBoxLayout()
        self.btn_add = QPushButton("➕ Nuevo")
        self.btn_add.clicked.connect(self.add_mat)
        self.btn_del = QPushButton("➖ Borrar")
        self.btn_del.clicked.connect(self.del_mat)
        btn_box.addWidget(self.btn_add)
        btn_box.addWidget(self.btn_del)
        
        left_layout.addWidget(self.list_widget)
        left_layout.addLayout(btn_box)
        layout.addLayout(left_layout, 1)

        right_group = QGroupBox("Propiedades")
        form = QFormLayout()
        
        self.inp_name = QLineEdit()
        self.inp_name.editingFinished.connect(self.save_temp)
        
        self.inp_density = QDoubleSpinBox()
        self.inp_density.setRange(0.01, 50.0)
        self.inp_density.setSuffix(" g/cm³")
        self.inp_density.setDecimals(3)
        self.inp_density.valueChanged.connect(self.save_temp)
        
        self.inp_cost = QDoubleSpinBox()
        self.inp_cost.setRange(0.0, 10000.0)
        self.inp_cost.setPrefix("€ ")
        self.inp_cost.setSuffix(" / kg")
        self.inp_cost.valueChanged.connect(self.save_temp)

        form.addRow("Nombre:", self.inp_name)
        form.addRow("Densidad:", self.inp_density)
        form.addRow("Precio:", self.inp_cost)
        right_group.setLayout(form)
        
        right_full = QVBoxLayout()
        right_full.addWidget(right_group)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        
        self.buttons.button(QDialogButtonBox.StandardButton.Save).setText("Guardar")
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        
        right_full.addWidget(self.buttons)
        
        layout.addLayout(right_full, 2)
        
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

    def on_select(self, current, prev):
        if not current: return
        self.selected_key = current.text()
        data = self.materials[self.selected_key]
        
        self.inp_name.blockSignals(True)
        self.inp_density.blockSignals(True)
        self.inp_cost.blockSignals(True)
        
        self.inp_name.setText(self.selected_key)
        self.inp_density.setValue(data['density'])
        self.inp_cost.setValue(data['cost'])
        
        self.inp_name.blockSignals(False)
        self.inp_density.blockSignals(False)
        self.inp_cost.blockSignals(False)

    def save_temp(self):
        if not self.list_widget.currentItem(): return
        old_name = self.selected_key
        new_name = self.inp_name.text().strip()
        if not new_name: return

        new_data = {'density': self.inp_density.value(), 'cost': self.inp_cost.value()}
        
        if old_name != new_name:
            if new_name in self.materials:
                QMessageBox.warning(self, "Error", "Nombre duplicado")
                self.inp_name.setText(old_name)
                return
            del self.materials[old_name]
            self.materials[new_name] = new_data
            self.selected_key = new_name
            self.list_widget.currentItem().setText(new_name)
        else:
            self.materials[old_name] = new_data

    def add_mat(self):
        name = "Nuevo Material"
        i = 1
        while name in self.materials:
            name = f"Nuevo Material {i}"
            i += 1
        self.materials[name] = {'density': 1.24, 'cost': 20.0}
        self.list_widget.addItem(name)
        self.list_widget.setCurrentRow(self.list_widget.count()-1)

    def del_mat(self):
        row = self.list_widget.currentRow()
        if row < 0: return
        item = self.list_widget.currentItem()
        del self.materials[item.text()]
        self.list_widget.takeItem(row)

    def get_data(self):
        return self.materials