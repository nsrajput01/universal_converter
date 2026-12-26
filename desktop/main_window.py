import os
import shutil
import zipfile
import tempfile

from pathlib import Path
from PySide6.QtWidgets import QComboBox, QListWidget, QAbstractItemView
from PySide6.QtWidgets import QComboBox
from converters.image_converter import convert_image
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QFileDialog,
    QFrame, QListWidget, QStackedWidget, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class UniversalConverter(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Universal Converter")
        self.setMinimumSize(1100, 700)
        self.resize(1250, 780)

        self.files = []

        self.setStyleSheet("""
            QMainWindow {
                background-color: #101116;
            }

            QWidget {
                color: #F1F1F5;
                font-family: Segoe UI;
            }

            QFrame#Sidebar {
                background-color: #171820;
                border-right: 1px solid #292A35;
            }

            QPushButton {
                background-color: transparent;
                color: #A5A6B5;
                border: none;
                padding: 13px;
                text-align: left;
                border-radius: 8px;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #292A38;
                color: white;
            }

            QPushButton#Primary {
                background-color: #7657F6;
                color: white;
                font-weight: bold;
                padding: 13px 20px;
            }

            QPushButton#Primary:hover {
                background-color: #896FFF;
            }

            QFrame#Card {
                background-color: #1B1D27;
                border: 1px solid #30313D;
                border-radius: 12px;
            }

            QLabel#Title {
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#Subtitle {
                color: #999BAA;
                font-size: 13px;
            }

            QListWidget {
                background-color: #171820;
                border: 1px solid #30313D;
                border-radius: 8px;
                padding: 8px;
            }
        """)

        self.setup_ui()

    def setup_ui(self):

        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SIDEBAR

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(240)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(18, 25, 18, 20)

        logo = QLabel("✦  Universal")
        logo.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: #947CFF;
        """)

        subtitle = QLabel("CONVERTER")
        subtitle.setStyleSheet("""
            color: #77798B;
            font-size: 10px;
            letter-spacing: 3px;
        """)

        side_layout.addWidget(logo)
        side_layout.addWidget(subtitle)
        side_layout.addSpacing(40)

        nav_items = [
            "⌂   Dashboard",
            "▧   Image Converter",
            "▤   PDF Converter",
            "▥   Document Converter",
            "♫   Audio Converter",
            "▷   Video Converter",
            "◷   History"
        ]

        for item in nav_items:

            button = QPushButton(item)
            button.clicked.connect(
                lambda checked=False, name=item: self.navigate(name)
            )

            side_layout.addWidget(button)

        side_layout.addStretch()

        version = QLabel("UNIVERSAL CONVERTER\nVersion 1.0.0")
        version.setStyleSheet("color: #77798B; font-size: 10px;")
        side_layout.addWidget(version)

        # MAIN CONTENT

        self.stack = QStackedWidget()

        dashboard = self.create_dashboard()
        self.stack.addWidget(dashboard)

        image_page = self.create_image_converter()
        self.stack.addWidget(image_page)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack)

        self.setCentralWidget(main_widget)

    def create_dashboard(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.setContentsMargins(35, 30, 35, 25)
        layout.setSpacing(20)

        # HEADER

        header = QHBoxLayout()

        title = QLabel("Dashboard")
        title.setObjectName("Title")

        welcome = QLabel("Welcome to your file conversion workspace")
        welcome.setObjectName("Subtitle")

        header.addWidget(title)
        header.addStretch()

        header.addWidget(QLabel("●  Ready"))
        layout.addLayout(header)

        layout.addWidget(welcome)

        # UPLOAD CARD

        upload_card = QFrame()
        upload_card.setObjectName("Card")

        upload_layout = QVBoxLayout(upload_card)
        upload_layout.setContentsMargins(25, 30, 25, 30)
        upload_layout.setSpacing(15)

        upload_title = QLabel("Upload your files")
        upload_title.setStyleSheet(
            "font-size: 21px; font-weight: bold;"
        )

        upload_description = QLabel(
            "Drag and drop files here or browse your computer"
        )
        upload_description.setObjectName("Subtitle")

        browse_button = QPushButton("＋  Browse Files")
        browse_button.setObjectName("Primary")
        browse_button.setFixedWidth(180)
        browse_button.clicked.connect(self.browse_files)

        upload_layout.addWidget(
            upload_title, alignment=Qt.AlignmentFlag.AlignCenter
        )

        upload_layout.addWidget(
            upload_description,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        upload_layout.addSpacing(10)

        upload_layout.addWidget(
            browse_button,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        upload_layout.addSpacing(15)

        self.file_list = QListWidget()
        self.file_list.setMinimumHeight(100)
        self.file_list.setMaximumHeight(140)

        upload_layout.addWidget(self.file_list)

        layout.addWidget(upload_card)

        # CONVERTER CATEGORIES

        category_title = QLabel("Available Converters")
        category_title.setStyleSheet(
            "font-size: 21px; font-weight: bold;"
        )

        layout.addWidget(category_title)

        categories = [
            ("▧", "Image Converter", "PNG, JPG, WEBP, BMP"),
            ("▤", "PDF Converter", "PDF, Word, TXT"),
            ("▥", "Document Converter", "DOCX, TXT, PDF"),
            ("♫", "Audio Converter", "MP3, WAV, OGG"),
            ("▷", "Video Converter", "MP4, AVI, MKV")
        ]

        category_layout = QHBoxLayout()

        for icon, name, formats in categories:

            card = QFrame()
            card.setObjectName("Card")
            card.setMinimumHeight(125)

            card_layout = QVBoxLayout(card)

            icon_label = QLabel(icon)
            icon_label.setStyleSheet(
                "font-size: 25px; color: #947CFF;"
            )

            name_label = QLabel(name)
            name_label.setStyleSheet(
                "font-size: 13px; font-weight: bold;"
            )

            format_label = QLabel(formats)
            format_label.setStyleSheet(
                "font-size: 10px; color: #999BAA;"
            )

            card_layout.addWidget(icon_label)
            card_layout.addWidget(name_label)
            card_layout.addWidget(format_label)

            category_layout.addWidget(card)

        layout.addLayout(category_layout)

        # FOOTER

        footer = QLabel(
            "Secure • Fast • Simple  |  Universal Converter"
        )

        footer.setStyleSheet(
            "color: #77798B; font-size: 11px;"
        )

        layout.addStretch()
        layout.addWidget(footer)

        return page

    def browse_files(self):

        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Files",
            "",
            "All Files (*.*)"
        )

        if files:

            self.files.extend(files)

            for file in files:
                self.file_list.addItem(file)

    def navigate(self, name):

        if "Dashboard" in name:
            self.stack.setCurrentIndex(0)

        elif "Image Converter" in name:
            self.stack.setCurrentIndex(1)

        else:
            QMessageBox.information(
                self,
                "Coming Soon",
                f"{name} will be available soon!"
            )
    def create_image_converter(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(15)

        title = QLabel("Image Converter")
        title.setObjectName("Title")

        description = QLabel(
            "Convert multiple images into different formats."
        )
        description.setObjectName("Subtitle")

        layout.addWidget(title)
        layout.addWidget(description)

        self.image_paths = []
        self.converted_files = []

        # SELECTED FILES

        layout.addWidget(QLabel("Selected Images"))

        self.image_list = QListWidget()
        self.image_list.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection
        )
        self.image_list.setMinimumHeight(130)

        layout.addWidget(self.image_list)

        browse = QPushButton("＋ Browse Multiple Images")
        browse.setObjectName("Primary")
        browse.clicked.connect(self.select_images)

        layout.addWidget(browse)

        # OUTPUT FORMAT

        layout.addWidget(QLabel("Select Output Format"))

        self.image_format = QComboBox()

        self.image_format.addItems([
            "PNG",
            "JPG",
            "WEBP",
            "BMP",
            "TIFF",
            "JEIC"
        ])

        layout.addWidget(self.image_format)

        # CONVERT BUTTON

        convert_button = QPushButton("Convert All Images")
        convert_button.setObjectName("Primary")

        convert_button.clicked.connect(
            self.convert_all_images
        )

        layout.addWidget(convert_button)

        # CONVERTED FILES

        layout.addWidget(QLabel("Converted Images"))

        self.converted_list = QListWidget()

        self.converted_list.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.converted_list.setMinimumHeight(120)

        layout.addWidget(self.converted_list)

        # DOWNLOAD BUTTONS

        buttons = QHBoxLayout()

        self.download_one = QPushButton(
            "Download Selected"
        )

        self.download_one.clicked.connect(
            self.download_selected
        )

        self.download_all = QPushButton(
            "Download All (ZIP)"
        )

        self.download_all.setObjectName("Primary")

        self.download_all.clicked.connect(
            self.download_all_images
        )

        buttons.addWidget(self.download_one)
        buttons.addWidget(self.download_all)

        layout.addLayout(buttons)

        self.image_status = QLabel(
            "Ready to convert."
        )

        self.image_status.setObjectName("Subtitle")

        layout.addWidget(self.image_status)

        layout.addStretch()

        return page


    def select_images(self):

        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Multiple Images",
            "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp *.tiff *.tif *.heic)"
        )

        if files:

            for file in files:

                if file not in self.image_paths:

                    self.image_paths.append(file)

                    self.image_list.addItem(
                        os.path.basename(file)
                    )

            self.image_status.setText(
                f"{len(self.image_paths)} images selected."
            )

    def convert_all_images(self):

        if not self.image_paths:

            QMessageBox.warning(
                self,
                "No Images",
                "Please select images first."
            )

            return

        output_format = self.image_format.currentText()

        output_dir = os.path.join(
            tempfile.gettempdir(),
            "UniversalConverter",
            "converted"
        )

        os.makedirs(output_dir, exist_ok=True)

        self.converted_files.clear()
        self.converted_list.clear()

        success_count = 0
        failed_count = 0

        for index, image_path in enumerate(self.image_paths):

            filename = Path(image_path).stem

            extension = output_format.lower()

            if extension == "jpg":
                extension = "jpg"

            output_path = os.path.join(
                output_dir,
                f"{filename}_{index + 1}.{extension}"
            )

            success, message = convert_image(
                image_path,
                output_path,
                output_format
            )

            if success:

                self.converted_files.append(output_path)

                self.converted_list.addItem(
                    f"✓ {os.path.basename(output_path)}"
                )

                success_count += 1

            else:

                self.converted_list.addItem(
                    f"✗ {os.path.basename(image_path)} - {message}"
                )

                failed_count += 1

        self.image_status.setText(
            f"Completed: {success_count} | Failed: {failed_count}"
        )

        QMessageBox.information(
            self,
            "Conversion Complete",
            f"Successfully converted: {success_count}\n"
            f"Failed: {failed_count}"
        )
        
    def download_selected(self):

        index = self.converted_list.currentRow()

        if index < 0 or index >= len(self.converted_files):

            QMessageBox.warning(
                self,
                "Select File",
                "Please select a converted image."
            )

            return

        source = self.converted_files[index]

        destination, _ = QFileDialog.getSaveFileName(
            self,
            "Save Converted Image",
            os.path.basename(source),
            "All Files (*.*)"
        )

        if destination:

            try:

                shutil.copy2(source, destination)

                QMessageBox.information(
                    self,
                    "Downloaded",
                    "Image saved successfully!"
                )

            except Exception as error:

                QMessageBox.critical(
                    self,
                    "Error",
                    str(error)
                )
                
    def download_all_images(self):

        if not self.converted_files:

            QMessageBox.warning(
                self,
                "No Files",
                "Please convert images first."
            )

            return

        zip_path, _ = QFileDialog.getSaveFileName(
            self,
            "Download All Images",
            "Converted_Images.zip",
            "ZIP Archive (*.zip)"
        )

        if not zip_path:
            return

        if not zip_path.lower().endswith(".zip"):
            zip_path += ".zip"

        try:

            with zipfile.ZipFile(
                zip_path,
                "w",
                zipfile.ZIP_DEFLATED
            ) as zip_file:

                for file in self.converted_files:

                    zip_file.write(
                        file,
                        os.path.basename(file)
                    )

            QMessageBox.information(
                self,
                "Success",
                f"All images downloaded successfully!\n\n{zip_path}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Download Error",
                str(error)
            )
            
    def convert_selected_image(self):

        if not self.image_path:

            QMessageBox.warning(
                self,
                "No Image",
                "Please select an image first."
            )

            return

        output_format = self.image_format.currentText()

        output_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Converted Image",
            f"converted_image.{output_format.lower()}",
            f"{output_format} Files (*.{output_format.lower()})"
        )

        if not output_path:
            return

        if not output_path.lower().endswith(
            "." + output_format.lower()
        ):

            output_path += "." + output_format.lower()

        success, message = convert_image(
            self.image_path,
            output_path,
            output_format
        )

        if success:

            self.image_status.setText(
                "Conversion completed successfully!"
            )

            QMessageBox.information(
                self,
                "Success",
                f"Image saved successfully!\n\n{output_path}"
            )

        else:

            self.image_status.setText(
                "Conversion failed."
            )

            QMessageBox.critical(
                self,
                "Error",
                message
            )    


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = UniversalConverter()
    window.show()

    sys.exit(app.exec())