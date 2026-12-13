from PyQt5 import QtCore, QtWidgets

from utils.file_utils import default_download_folder


class StoriesTab(QtWidgets.QWidget):
    """Independent Stories controls; backend enabled after integration."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = QtCore.QSettings()
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(QtWidgets.QLabel("Instagram Stories"))
        form = QtWidgets.QFormLayout()
        self.urls = []
        for index in range(4):
            field = QtWidgets.QLineEdit()
            field.setPlaceholderText("https://www.instagram.com/stories/...")
            form.addRow("Campo %02d:" % (index + 1), field)
            self.urls.append(field)
        self.media_type = QtWidgets.QComboBox()
        for label, value in (("Fotos e vídeos", "all"),
                             ("Somente vídeos", "video"),
                             ("Somente fotos", "photo")):
            self.media_type.addItem(label, value)
        form.addRow("Conteúdo:", self.media_type)
        self.size_limit = QtWidgets.QComboBox()
        for label, value in (("Original", 0), ("50 MB", 50000000),
                             ("95 MB (recomendado)", 95000000),
                             ("100 MB", 100000000)):
            self.size_limit.addItem(label, value)
        index = self.size_limit.findData(
            self.settings.value("stories/size_limit", 95000000, type=int))
        self.size_limit.setCurrentIndex(index if index >= 0 else 2)
        self.size_limit.currentIndexChanged.connect(self._save_limit)
        self.media_type.currentIndexChanged.connect(
            lambda _: self.size_limit.setEnabled(self.media_type.currentData() != "photo"))
        form.addRow("Tamanho máximo por vídeo:", self.size_limit)
        self.folder = QtWidgets.QLineEdit(
            self.settings.value("stories/folder", default_download_folder()))
        folder_row = QtWidgets.QHBoxLayout()
        folder_row.addWidget(self.folder)
        browse = QtWidgets.QPushButton("Selecionar")
        browse.clicked.connect(self._browse)
        folder_row.addWidget(browse)
        form.addRow("Salvar em:", folder_row)
        layout.addLayout(form)
        self.download_btn = QtWidgets.QPushButton("Baixar Stories")
        self.download_btn.setEnabled(False)
        layout.addWidget(self.download_btn)
        self.status = QtWidgets.QLabel("Integração de autenticação e download pendente.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        layout.addStretch()

    def _save_limit(self, _index):
        self.settings.setValue("stories/size_limit", self.size_limit.currentData())

    def _browse(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Salvar Stories", self.folder.text())
        if folder:
            self.folder.setText(folder)
            self.settings.setValue("stories/folder", folder)
