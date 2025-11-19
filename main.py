import minecraft_launcher_lib as mll
import subprocess
from random_username.generate import generate_username
from uuid import uuid1
from minecraft_launcher_lib.utils import get_minecraft_directory
import sys
import os
from PySide6.QtWidgets import (QApplication, QMainWindow, QPushButton, QComboBox,
                               QLabel, QProgressBar, QWidget, QHBoxLayout, QVBoxLayout,
                               QSizePolicy, QLineEdit, QSpacerItem)
from PySide6.QtGui import QFont, QPixmap, QColor, QPainter, QPainterPath, QIcon
from PySide6.QtCore import Qt, QSize, QRectF
import configparser
from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt, QThread, Signal)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QProgressBar, QPushButton,
    QSizePolicy, QSpacerItem, QVBoxLayout, QWidget)
from PySide6 import QtCore, QtWidgets, QtGui
import shutil


version = '1.12.2-14.23.5.2860'

versioncmd='1.12.2-forge-14.23.5.2860'

minecraft_directory = get_minecraft_directory().replace('.minecraft', '.stariboh')
if not os.path.exists(minecraft_directory):
    os.makedirs(minecraft_directory)
data_directory = os.path.join(minecraft_directory, 'data_stariboh')
if not os.path.exists(data_directory):
    os.makedirs(data_directory)

def resource_path(relative_path):  
    try: 
    # PyInstaller создает временную папку и сохраняет путь в _MEIPASS 
        base_path = sys._MEIPASS 
    except Exception: 
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

path=resource_path('modpack/yoooo 1.0.0.mrpack')

def copy_file(source_path, destination_path, filename):
    source_file = os.path.join(source_path, filename)
    destination_file = os.path.join(destination_path, filename)

    try:
        if not os.path.exists(source_file):
            print(f"Ошибка: Исходный файл не найден: {source_file}")
            return False


        # Копируем файл
        shutil.copy2(source_file, destination_file)
        print(f"Файл '{filename}' успешно скопирован из '{source_path}' в '{destination_path}'")
        return True

    except Exception as e:
        print(f"Ошибка при копировании файла: {e}")
        return False


class LaunchThread(QThread):
    launch_setup_signal = Signal(str, str, str, str)
    progress_update_signal = Signal(int, int, str)
    state_update_signal = Signal(bool)

    resolution_id = '1920:1080'
    username = ''
    ram = ''
    lang = ''

    progress = 0
    progress_max = 0
    progress_label = ''

    def __init__(self):
        super().__init__()
        self.launch_setup_signal.connect(self.launch_setup)

    def launch_setup(self, resolution_id, username, ram, lang):
        self.resolution_id = resolution_id 
        self.username = username
        self.ram = ram
        self.lang = lang

    def update_progress_label(self, value):
        self.progress_label = value
        self.progress_update_signal.emit(self.progress, self.progress_max, self.progress_label)
    def update_progress(self, value):
        self.progress = value
        self.progress_update_signal.emit(self.progress, self.progress_max, self.progress_label)
    def update_progress_max(self, value):
        self.progress_max = value
        self.progress_update_signal.emit(self.progress, self.progress_max, self.progress_label)

    def modify_options_file(self, lang):
      options_file_path = os.path.join(minecraft_directory, 'options.txt')
      try:
        with open(options_file_path, 'r') as file:
            lines = file.readlines()
        
        lang_line_found = False
        for i, line in enumerate(lines):
            if line.startswith('lang:'):
                lines[i] = f'lang:{lang}\n'
                lang_line_found = True
                break

        if not lang_line_found:
            lines.append(f'lang:{lang}\n')

        with open(options_file_path, 'w') as file:
           file.writelines(lines)

      except FileNotFoundError:
        with open(options_file_path, 'w') as file:
             file.write(f'lang:{lang}\n') #Создаем файл и записываем строку


    def run(self):
        self.state_update_signal.emit(True)
        source_directory = resource_path('modpack')   # Исходная папка
        destination_directory = minecraft_directory+'\mods' # Папка назначения
        file_to_copy = 'BetterFps-1.4.8.jar'   # Файл, который нужно скопировать

        mll.forge.install_forge_version(versionid = version, path=minecraft_directory, callback={ 'setStatus' : self.update_progress_label, 'setProgress' : self.update_progress, 'setMax' : self.update_progress_max })
        mll.mrpack.install_mrpack(path, minecraft_directory, callback={ 'setStatus' : self.update_progress_label, 'setProgress' : self.update_progress, 'setMax' : self.update_progress_max })
        copy_file(source_directory, destination_directory, file_to_copy)
        
        #resolution = self.Resolution.currentText()
        #resolution = '1920:1080'
        if self.resolution_id == '':
            self.resolution_id = '1280:720'
            width, height = map(int, self.resolution_id.split(':'))
        width, height = map(int, self.resolution_id.split(':'))
        if self.username == '':
            self.username = generate_username()[0]
        if self.ram == '':
             self.ram = '4096'
        if self.lang == '':
             self.lang = 'en_us'

        self.modify_options_file(self.lang)

        jvm_args = [f'-Xmx{self.ram}M', f'-Duser.language={self.lang}']
        options = {
            'username': self.username,
            'uuid': str(uuid1()),
            'token': '',
            "customResolution": True,
            "resolutionWidth": str(width), 
            "resolutionHeight": str(height),
            'jvmArguments': jvm_args 
        }

        command = mll.command.get_minecraft_command(version=versioncmd, minecraft_directory=minecraft_directory, options=options)
        process = subprocess.Popen(command, creationflags=subprocess.CREATE_NO_WINDOW)
        process.wait()

        self.state_update_signal.emit(False)




class RoundedWindow(QMainWindow):
    def __init__(self):
        super().__init__()


        self.setWindowTitle("YOOOO")
        self.setFixedSize(800, 600)
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.is_maximized = False
        self.current_view = "main"
        self.current_theme = "black"
        self.settings_file = os.path.join(data_directory, "settings.ini")
        icon_path = resource_path('resources/icon.ico')
        icon = QIcon(icon_path)
        self.setWindowIcon(icon)
        # Загрузка настроек при инициализации
        self.load_settings()

        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)

        # Кнопки свернуть и закрыть
        self.control_layout = QHBoxLayout()
        self.minimize_button = QPushButton("")
        self.minimize_button.setObjectName("minimize_button")
        self.minimize_button.clicked.connect(self.showMinimized)
        self.close_button = QPushButton("")
        self.close_button.setObjectName("close_button")
        self.close_button.clicked.connect(self.close)
        self.control_layout.addStretch(1)
        self.control_layout.addWidget(self.minimize_button)
        self.control_layout.addWidget(self.close_button)
        self.main_layout.addLayout(self.control_layout)
        # Загружаем иконки после создания кнопок
        self.minimize_button.setIcon(QIcon(resource_path('resources/minimize.png')))
        self.close_button.setIcon(QIcon(resource_path('resources/close.png')))

        # Создаем виджет для главного окна
        self.main_widget = QWidget()
        self.main_layout_widget = QVBoxLayout(self.main_widget)
        self.create_main_ui()

        # Создаем виджет для настроек
        self.settings_widget = QWidget()
        self.settings_widget.setObjectName("settings_widget")
        self.settings_layout = QVBoxLayout(self.settings_widget)
        self.settings_layout.setContentsMargins(20, 20, 20, 20)
        self.create_settings_ui()

        # Кнопка настроек в левом углу
        self.settings_button = QPushButton("")
        self.settings_button.setObjectName("settings_button")
        self.settings_button.setIcon(QIcon(resource_path('resources/settings_icon.png')))
        self.settings_button.clicked.connect(self.toggle_view)
        self.bottom_layout = QHBoxLayout()
        self.bottom_layout.addWidget(self.settings_button)
        self.bottom_layout.addStretch(1)
        self.main_layout.addLayout(self.bottom_layout)

        # Apply Styles
        self.apply_styles()
        self.launch_thread = LaunchThread()
        self.launch_thread.state_update_signal.connect(self.state_update)
        self.launch_thread.progress_update_signal.connect(self.update_progress) 

        self.main_layout.addWidget(self.main_widget)

    

    def apply_styles(self):
        if self.current_theme == "black":
            background_color = "#212121"
            button_color = "#424242"
            text_color = "#FFFFFF"
        elif self.current_theme == "pink":
            background_color = "#FCE4EC"
            button_color = "#F8BBD0"
            text_color = "#212121"
        elif self.current_theme == "purple":
            background_color = "#EDE7F6"
            button_color = "#CE93D8"
            text_color = "#212121"

        arrow_path = resource_path('resources/down_arrow.png')
        # Стили для всего окна и его элементов
        style = f"""
            QMainWindow {{
                background-color: transparent;
                border-radius: 20px;
            }}
           
            QWidget {{
                background-color: transparent; 
            }}

            QLabel {{
                color: {text_color};
                font-size: 14px;
            }}
           
            QPushButton {{
                background-color: {button_color};
                color: {text_color};
                border: none;
                border-radius: 10px;
                padding: 10px;
            }}

            QPushButton:hover {{
                background-color: #5C5C5C;
            }}
            
            QPushButton:hover#minimize_button,
            QPushButton:hover#close_button {{
              background-color: transparent;
              border: none;
           }}

           QPushButton:hover#settings_button,
           QPushButton:hover#back_button {{
            background-color: transparent;
            border: none;
           }}

            QComboBox {{
                background-color: {button_color};
                color: {text_color};
                border: none;
                border-radius: 10px;
                padding: 8px;
            }}
            QComboBox:focus {{
                border: 1px solid #FFFFFF;
            }}

            QComboBox::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 20px;
                border-left-width: 0px;
                border-left-color: darkgray;
                border-left-style: solid;
                border-top-right-radius: 10px;
                border-bottom-right-radius: 10px;
            }}

            QComboBox::down-arrow {{
                image: url({arrow_path});
                width: 15px;
                height: 15px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {button_color};
                color: {text_color};
                border-radius: 5px;
                selection-background-color: #5C5C5C;
            }}

            QLineEdit {{
                background-color: {button_color};
                color: {text_color};
                border: none;
                border-radius: 10px;
                padding: 8px;
            }}

            QLineEdit:focus {{
                border: 1px solid #FFFFFF;
            }}
            QProgressBar {{
                border: none;
                border-radius: 10px;
                text-align: center;
                background-color: {button_color};
                color: #000000;
            }}

            QProgressBar::chunk {{
                background-color: #FFFFFF;
                border-radius: 10px;
            }}

            #settings_widget{{
                background-color: transparent;
            }}
        """

        self.setStyleSheet(style)

    def create_main_ui(self):
        # Картинка сверху
        def resource_path(relative_path):  
            try: 
                # PyInstaller создает временную папку и сохраняет путь в _MEIPASS 
                base_path = sys._MEIPASS 
            except Exception: 
                base_path = os.path.abspath(".")

            return os.path.join(base_path, relative_path)
        self.image_label = QLabel()
        pixmap = QPixmap(resource_path('resources/BACKGROUND.png'))
        if pixmap.isNull():
            pixmap = QPixmap(100, 100)
            pixmap.fill(QColor("#5c5c5c"))
        self.image_label.setPixmap(pixmap.scaled(QSize(200, 200), Qt.KeepAspectRatio))
        self.image_label.setAlignment(Qt.AlignCenter)
        self.main_layout_widget.addWidget(self.image_label, alignment=Qt.AlignCenter)

        # QLineEdit для имени пользователя
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("Имя пользователя")
        self.username_edit.setAlignment(Qt.AlignCenter)
        self.main_layout_widget.addWidget(self.username_edit)

         # Set initial username from settings or use default
        if hasattr(self, 'saved_username'):
          self.username_edit.setText(self.saved_username)

        # Прогресс бар
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(20)
        self.progress_bar.setVisible(False)
        self.main_layout_widget.addWidget(self.progress_bar)

        # Пушбаттон для старта
        self.start_button = QPushButton("Старт")
        self.start_button.setFont(QFont("Arial", 12, QFont.Bold))
        self.main_layout_widget.addWidget(self.start_button, alignment=Qt.AlignCenter)
        self.start_button.clicked.connect(self.launch_game)

    def create_settings_ui(self):
        # Кнопка назад
        def resource_path(relative_path):  
            try: 
                # PyInstaller создает временную папку и сохраняет путь в _MEIPASS 
                base_path = sys._MEIPASS 
            except Exception: 
                base_path = os.path.abspath(".")

            return os.path.join(base_path, relative_path)
        self.back_button = QPushButton("")
        self.back_button.setObjectName("back_button")
        self.back_button.setIcon(QIcon(resource_path('resources/back_icon.png')))
        self.back_button.clicked.connect(self.toggle_view)
        back_button_layout = QHBoxLayout()
        back_button_layout.addWidget(self.back_button)
        back_button_layout.addStretch(1)
        self.settings_layout.addLayout(back_button_layout)

        # Настройка resolution
        self.resolution_label = QLabel("Разрешение:")
        self.resolution_combo = QComboBox()
        resolutions = [
        '1920:1080',  # Full HD (16:9)
        '1280:720',   # HD (16:9)
        '2560:1440',  # QHD/2K (16:9)
        '3840:2160',  # 4K UHD (16:9)
        '1600:900',   # HD+ (16:9)
        '1366:768',   # Широкоформатный (16:9)
        '1024:768',   # XGA (4:3)
        '1280:1024',  # SXGA (5:4)
        '800:600',    # SVGA (4:3)
        '640:480',    # VGA (4:3)
        ]
        self.resolution_combo.addItems(resolutions)
        resolution_layout = QHBoxLayout()
        resolution_layout.addWidget(self.resolution_label)
        resolution_layout.addWidget(self.resolution_combo)
        self.settings_layout.addLayout(resolution_layout)
        
        # Set initial value from settings or use default
        if hasattr(self, 'resolution'):
          self.resolution_combo.setCurrentText(self.resolution)
          
        # Добавляем пространство после разрешения
        self.add_vertical_spacing()

        # Настройка пути до программы
        self.path_label = QLabel("Путь до программы:")
        self.path_edit = QLineEdit()
        self.path_edit.setReadOnly(True)
        self.path_edit.setText(minecraft_directory)
        self.open_folder_button = QPushButton("Открыть папку")
        self.open_folder_button.clicked.connect(self.open_folder)
        path_layout = QHBoxLayout()
        path_layout.addWidget(self.path_label)
        path_layout.addWidget(self.path_edit)
        path_layout.addWidget(self.open_folder_button)
        self.settings_layout.addLayout(path_layout)

        # Добавляем пространство после пути
        self.add_vertical_spacing()

        # Настройка количества ОЗУ
        self.ram_label = QLabel("Количество ОЗУ (МБ):")
        self.ram_edit = QLineEdit()
        self.ram_edit.setPlaceholderText("Введите количество ОЗУ")
        ram_layout = QHBoxLayout()
        ram_layout.addWidget(self.ram_label)
        ram_layout.addWidget(self.ram_edit)
        self.settings_layout.addLayout(ram_layout)

        if hasattr(self, 'ram'):
            self.ram_edit.setText(str(self.ram))
            
        # Добавляем пространство после ОЗУ
        self.add_vertical_spacing()

        # Настройка темы
        self.theme_label = QLabel("Тема:")
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["black", "pink", "purple"])
        self.theme_combo.setCurrentText(self.current_theme)
        self.theme_combo.currentIndexChanged.connect(self.change_theme)
        theme_layout = QHBoxLayout()
        theme_layout.addWidget(self.theme_label)
        theme_layout.addWidget(self.theme_combo)
        self.settings_layout.addLayout(theme_layout)
         # Настройка языка
        self.lang_label = QLabel("Язык:")
        self.lang_combo = QComboBox()
        self.language_map = {
            "Английский": "en_us",
            "Русский": "ru_ru",
            "Украинский": "uk_ua",
            "Немецкий": "de_de",
            "Французский": "fr_fr",
            "Испанский": "es_es",
            "Японский": "ja_jp"
        }
        self.lang_combo.addItems(list(self.language_map.keys()))
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(self.lang_label)
        lang_layout.addWidget(self.lang_combo)
        self.settings_layout.addLayout(lang_layout)

        # Set initial value from settings or use default
        if hasattr(self, 'language'):
          self.lang_combo.setCurrentText(self.language)

        # Добавляем пространство после языка
        self.add_vertical_spacing()

    def add_vertical_spacing(self, height=20):
        spacer = QSpacerItem(20, height, QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.settings_layout.addItem(spacer)

    def toggle_view(self):
        if self.current_view == "main":
            self.current_view = "settings"
            self.main_layout.replaceWidget(self.main_widget, self.settings_widget)
            self.main_widget.hide()
            self.settings_button.hide()
            self.settings_widget.show()
        else:
            self.current_view = "main"
            self.main_layout.replaceWidget(self.settings_widget, self.main_widget)
            self.settings_widget.hide()
            self.main_widget.show()
            self.settings_button.show()
        # Сохранение настроек при переключении
        self.save_settings()


    def open_folder(self):
        folder_path = self.path_edit.text()
        if os.path.exists(folder_path):
           os.startfile(folder_path)

    def paintEvent(self, event):
      painter = QPainter(self)
      painter.setRenderHint(QPainter.Antialiasing)

      path = QPainterPath()
      rect = self.rect()
      path.addRoundedRect(QRectF(rect), 20, 20)

      painter.setClipPath(path)
      painter.setPen(Qt.NoPen)
      if self.current_theme == "black":
           painter.fillRect(rect, QColor("#212121"))
      elif self.current_theme == "pink":
           painter.fillRect(rect, QColor("#FCE4EC"))
      elif self.current_theme == "purple":
           painter.fillRect(rect, QColor("#EDE7F6"))

    def mousePressEvent(self, event):
        self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
           delta = event.globalPosition().toPoint() - self.old_pos
           self.move(self.x() + delta.x(), self.y() + delta.y())
           self.old_pos = event.globalPosition().toPoint()

    def change_theme(self, index):
        themes = ["black", "pink", "purple"]
        self.current_theme = themes[index]
        self.apply_styles()
        self.update()  # Обновляем виджет, чтобы применить paintEvent

    def load_settings(self):
      config = configparser.ConfigParser()
      if os.path.exists(self.settings_file):
        config.read(self.settings_file)
        if 'Settings' in config:
            settings = config['Settings']
            self.current_theme = settings.get('theme', 'black')
            self.resolution = settings.get('resolution', '1920x1080')
            self.ram = settings.get('ram', '4096')  # Default 4GB if not present
            self.language = settings.get('language', 'Английский')
            self.saved_username = settings.get('username', '') # Load saved username
            try:
                self.ram = int(self.ram)  # Convert to int
            except ValueError:
                self.ram = 4096
            

    def save_settings(self):
        config = configparser.ConfigParser()
        selected_language_name = self.lang_combo.currentText()
        config['Settings'] = {
            'theme': self.current_theme,
            'resolution': self.resolution_combo.currentText(),
            'ram': self.ram_edit.text(),
            'language': selected_language_name,
            'username': self.username_edit.text() #Save entered username
        }
        with open(self.settings_file, 'w') as configfile:
            config.write(configfile)
        


    def state_update(self, value):
        self.start_button.setDisabled(value)
        self.progress_bar.setVisible(value)
        self.progress_bar.setTextVisible(value)
    def update_progress(self, progress, max_progress, label):
        self.progress_bar.setValue(progress)
        self.progress_bar.setMaximum(max_progress)
        self.progress_bar.setFormat(f"{label}")
    def launch_game(self):
        selected_language_name = self.lang_combo.currentText()
        selected_language_id = self.language_map.get(selected_language_name, "en_us")  # Получаем ID по названию, "en_us" по умолчанию

        self.launch_thread.launch_setup_signal.emit(self.resolution_combo.currentText(), self.username_edit.text(), self.ram_edit.text(), selected_language_id)
        self.launch_thread.start()


if __name__ == '__main__':
    QtWidgets.QApplication.setAttribute(QtCore.Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    app = QApplication(sys.argv)
    window = RoundedWindow()
    window.show()
    sys.exit(app.exec())
