from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QPoint, QRect, QTimer
from PyQt6.QtWidgets import QGraphicsOpacityEffect, QWidget

class UIAnimator:
    @staticmethod
    def fade_in(widget: QWidget, duration=800):
        
        # CORRECCIÓN: Si es una ventana principal, usamos windowOpacity (Nativo y seguro)
        if widget.isWindow():
            anim = QPropertyAnimation(widget, b"windowOpacity")
            anim.setDuration(duration)
            anim.setStartValue(0)
            anim.setEndValue(1)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
            widget._fade_anim = anim
            return

        # Si es un widget normal, usamos GraphicsEffect
        if not widget.graphicsEffect():
            opacity_effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(opacity_effect)
        else:
            opacity_effect = widget.graphicsEffect()
            
        anim = QPropertyAnimation(opacity_effect, b"opacity")
        anim.setDuration(duration)
        anim.setStartValue(0)
        anim.setEndValue(1)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        widget._fade_anim = anim 

    @staticmethod
    def slide_in_bottom(widget: QWidget, duration=600, delay=0):
        final_pos = widget.pos()
        start_pos = QPoint(final_pos.x(), final_pos.y() + 50)
        
        widget.move(start_pos)
        UIAnimator.fade_in(widget, duration)
        
        def start_slide():
            anim = QPropertyAnimation(widget, b"pos")
            anim.setDuration(duration)
            anim.setStartValue(start_pos)
            anim.setEndValue(final_pos)
            anim.setEasingCurve(QEasingCurve.Type.OutExpo)
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
            widget._slide_anim = anim
            
        if delay > 0:
            QTimer.singleShot(delay, start_slide)
        else:
            start_slide()

    @staticmethod
    def pulse_color(widget: QWidget):
        """Pequeña sacudida visual para feedback"""
        original_pos = widget.pos()
        
        anim = QPropertyAnimation(widget, b"pos")
        anim.setDuration(150)
        anim.setLoopCount(1)
        anim.setKeyValueAt(0, original_pos)
        anim.setKeyValueAt(0.2, QPoint(original_pos.x() - 4, original_pos.y()))
        anim.setKeyValueAt(0.8, QPoint(original_pos.x() + 4, original_pos.y()))
        anim.setKeyValueAt(1, original_pos)
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        widget._pulse_anim = anim