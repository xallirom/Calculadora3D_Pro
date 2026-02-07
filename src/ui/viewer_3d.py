from PyQt6.QtWidgets import QWidget, QVBoxLayout
from pyvistaqt import QtInteractor
import trimesh
import pyvista as pv

class Component3DViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        

        self.plotter = QtInteractor(self)
        self.plotter.set_background("#1e1e1e")
        
        axes_actor = self.plotter.add_axes(line_width=5)
        
        if axes_actor:
            for label_actor in [
                axes_actor.GetXAxisCaptionActor2D(),
                axes_actor.GetYAxisCaptionActor2D(),
                axes_actor.GetZAxisCaptionActor2D()
            ]:
                label_actor.GetCaptionTextProperty().SetColor(1, 1, 1)
                label_actor.GetCaptionTextProperty().SetShadow(False)
        
        self.plotter.enable_anti_aliasing()
        
        self.layout.addWidget(self.plotter.interactor)
        self.mesh_data = None

    def load_file(self, file_path):
        try:
            mesh = trimesh.load(file_path)
            
            if isinstance(mesh, trimesh.Scene):
                if len(mesh.geometry) == 0: return None
                mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))
            
            self.mesh_data = mesh
            
            self.plotter.clear()
            
            pv_mesh = pv.wrap(mesh)
            
            self.plotter.add_mesh(
                pv_mesh, 
                color="lightblue", 
                show_edges=True,
                edge_color="#1A1A1A",
                opacity=1.0,
                smooth_shading=True
            )
            
            self.plotter.reset_camera()
            
            return {
                "volume": mesh.volume / 1000.0,
                "area": mesh.area / 100.0
            }
        except Exception as e:
            print(f"Error cargando malla: {e}")
            return None