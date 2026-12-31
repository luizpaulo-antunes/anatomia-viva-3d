"""Offline volume rendering and orthogonal sections of the two female CT scans."""

from pathlib import Path

import numpy as np
import pyvista as pv
from pyvistaqt import QtInteractor
from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QComboBox, QDialog, QHBoxLayout, QLabel, QSlider, QStackedWidget, QVBoxLayout,
)

DATA = Path(__file__).with_name("data")
VOLUMES = (
    ("Corpo inteiro · Visible Human Female", "nlm_visible_female_ct.npz"),
    ("Cabeça, tronco e pelve · TotalSegmentator s1380", "female_ct_sections.npz"),
    ("Cabeça e face a 1 mm · Visible Human Female", "nlm_visible_female_head.npz"),
)
PLANES = ("Axial", "Coronal", "Sagital")
# Data arrays are indexed left, posterior, superior. Signs on the edge labels
# describe the viewer's left/right and top/bottom, not the patient's posture.
ORIENTATION = (
    "Direita → esquerda  ·  anterior ↑  posterior ↓",
    "Direita → esquerda  ·  superior ↑  inferior ↓",
    "Anterior → posterior  ·  superior ↑  inferior ↓",
)
WINDOWS = {"Tecidos moles": (-160, 240), "Osso": (-400, 1800), "Pulmão": (-1000, 400)}


def section(hu, plane, index):
    if plane == "Axial":
        return hu[:, :, index].T
    if plane == "Coronal":
        return hu[:, index, :].T[::-1]
    if plane == "Sagital":
        return hu[index, :, :].T[::-1]
    raise ValueError(f"Plano desconhecido: {plane}")


class CTViewer(QDialog):
    def __init__(self, parent=None, *, regional=False, point_m=None):
        super().__init__(parent)
        self.setWindowTitle("Tomografias femininas")
        self.resize(880, 760)
        self.plotter = None
        self.initial_point = point_m if regional else None
        layout = QVBoxLayout(self)
        row = QHBoxLayout()
        self.source = QComboBox()
        self.source.addItems([label for label, _ in VOLUMES])
        self.source.setCurrentIndex(int(regional))
        self.plane = QComboBox()
        self.plane.addItems([*PLANES, "Volume 3D"])
        self.window = QComboBox()
        self.window.addItems(WINDOWS.keys())
        for label, box in (("Aquisição", self.source), ("Vista", self.plane), ("Janela", self.window)):
            row.addWidget(QLabel(label))
            row.addWidget(box)
        layout.addLayout(row)
        self.stack = QStackedWidget()
        self.image = QLabel()
        self.image.setMinimumSize(180, 200)
        self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image.setStyleSheet("background: #101820")
        self.stack.addWidget(self.image)
        layout.addWidget(self.stack, 1)
        self.caption = QLabel()
        layout.addWidget(self.caption)
        self.credit = QLabel()
        self.credit.setWordWrap(True)
        self.credit.setOpenExternalLinks(True)
        layout.addWidget(self.credit)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        layout.addWidget(self.slider)
        self.slider.valueChanged.connect(self._draw_slice)
        self.plane.currentIndexChanged.connect(self._change_view)
        self.source.currentIndexChanged.connect(self._load)
        self.window.currentIndexChanged.connect(self._render)
        self._load()

    def _load(self):
        with np.load(DATA / VOLUMES[self.source.currentIndex()][1], allow_pickle=False) as data:
            self.hu = data["hu"]
            self.spacing = data["spacing_m"]
            self.origin = data["origin_m"]
        self.cursor = np.asarray(self.hu.shape) // 2
        if self.initial_point is not None:
            voxel = np.rint((np.asarray(self.initial_point) - self.origin) / self.spacing)
            self.cursor = np.clip(voxel, 0, np.asarray(self.hu.shape) - 1).astype(int)
            self.initial_point = None
        if self.plotter is not None:
            self.plotter.remove_actor("tomografia", render=False)
        if self.source.currentIndex() != 1:
            self.credit.setText("Courtesy of the U.S. National Library of Medicine · "
                                "<a href='https://www.nlm.nih.gov/research/visible/visible_human.html'>Visible Human Project</a>"
                                " · série histórica reamostrada para estudo.")
        else:
            self.credit.setText("Wasserthal e colaboradores · "
                                "<a href='https://doi.org/10.5281/zenodo.10047292'>TotalSegmentator v2.0.1</a> · "
                                "s1380 · CC BY 4.0.")
        self._change_view()

    def _change_view(self):
        mode = self.plane.currentIndex()
        is_volume = mode == 3
        self.slider.setVisible(not is_volume)
        if not is_volume:
            self.stack.setCurrentWidget(self.image)
            self.slider.blockSignals(True)
            self.slider.setRange(0, self.hu.shape[2 - mode] - 1)
            self.slider.setValue(int(self.cursor[2 - mode]))
            self.slider.blockSignals(False)
        self._render(reset_camera=True)

    def _render(self, *args, reset_camera=False):
        if self.plane.currentIndex() != 3:
            self._draw_slice()
            return
        if self.plotter is None:
            self.plotter = QtInteractor(self.stack, multi_samples=0)
            self.stack.addWidget(self.plotter)
            self.plotter.set_background("#101820")
        self.stack.setCurrentWidget(self.plotter)
        # The CPU ray caster samples in world units; use millimetres so its
        # native sampling step resolves thin cortical bone and facial surfaces.
        grid = pv.ImageData(dimensions=self.hu.shape, spacing=self.spacing * 1000, origin=self.origin * 1000)
        grid.point_data["HU"] = self.hu.ravel(order="F")
        tissue = self.window.currentText()
        # Control points are expressed in HU; separate color and opacity from
        # the planar window/level to keep air clear and cortical bone visible.
        styles = {
            "Osso": [
                (100, (0.5, 0.35, 0.25), 0), (200, (0.72, 0.53, 0.36), .025),
                (320, (0.87, 0.74, 0.57), .19), (550, (0.99, 0.90, 0.73), .58),
                (1100, (1., .99, .94), .95),
            ],
            "Tecidos moles": [
                (-650, (.48, .27, .18), 0), (-360, (.68, .42, .29), .028),
                (-110, (.82, .58, .44), .13), (45, (.91, .72, .60), .30),
                (170, (.85, .47, .38), .38), (460, (.98, .89, .74), .76),
            ],
            "Pulmão": [
                (-960, (.22, .30, .40), 0), (-840, (.55, .64, .75), .005),
                (-660, (.72, .80, .87), .045), (-470, (.86, .81, .79), .012),
                (-230, (.80, .71, .67), .001), (0, (.74, .65, .61), 0),
            ],
        }
        stops = styles[tissue]
        actor = self.plotter.add_volume(
            grid, scalars="HU", name="tomografia", clim=(stops[0][0], stops[-1][0]),
            opacity_unit_distance=2.0, mapper="fixed_point", shade=True,
            ambient=.54, diffuse=.66, show_scalar_bar=False, render=False,
        )
        colors = vtkColorTransferFunction()
        opacity = vtkPiecewiseFunction()
        for density, rgb, alpha in stops:
            colors.AddRGBPoint(density, *rgb)
            opacity.AddPoint(density, alpha)
        actor.prop.SetColor(colors)
        actor.prop.SetScalarOpacity(opacity)
        actor.prop.SetInterpolationTypeToLinear()
        if reset_camera:
            center = grid.center
            self.plotter.camera_position = [(center[0], center[1]-2000, center[2]), center, (0, 0, 1)]
            self.plotter.reset_camera(render=False)
        self.plotter.render()
        self.caption.setText("Volume de atenuação da tomografia · arraste para girar, use a roda para aproximar.")

    def _draw_slice(self):
        mode = self.plane.currentIndex()
        if mode == 3:
            return
        index = self.slider.value()
        self.cursor[2 - mode] = index
        data = section(self.hu, PLANES[mode], index)
        low, high = WINDOWS[self.window.currentText()]
        pixels = np.ascontiguousarray(np.clip((data.astype(np.float32)-low) * (255/(high-low)), 0, 255), dtype=np.uint8)
        height, width = pixels.shape
        image = QImage(pixels.data, width, height, pixels.strides[0], QImage.Format.Format_Grayscale8)
        # Scale by physical pixel size as well as viewport size.
        dx, dy = ((0, 1), (0, 2), (1, 2))[mode]
        aspect = width * self.spacing[dx] / (height * self.spacing[dy])
        h = max(1, min(self.image.height(), int(self.image.width()/aspect)))
        self.image.setPixmap(QPixmap.fromImage(image).scaled(max(1, round(h*aspect)), h,
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.caption.setText(f"Corte {index+1} de {self.slider.maximum()+1}  ·  {ORIENTATION[mode]}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "hu"):
            self._draw_slice()

    def done(self, result):
        if self.plotter is not None:
            self.plotter.close()
        super().done(result)
