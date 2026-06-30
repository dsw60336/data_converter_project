import argparse
import os
import sys
import json
import yaml
import xmltodict
import xml.parsers.expat

try:
    from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog, QMessageBox
    from PyQt5.QtCore import QThread, pyqtSignal
except ImportError:
    pass  # Obsłużone później, jeśli ktoś uruchomi GUI bez PyQt5

# Wspierane formaty zgodnie z dokumentacją projektu
SUPPORTED_EXTENSIONS = ['.xml', '.json', '.yml', '.yaml']

def load_json(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except json.JSONDecodeError as e:
        raise Exception(f"Plik {file_path} nie jest poprawnym plikiem JSON. Szczegóły: {e}")
    except FileNotFoundError:
        raise Exception(f"Nie znaleziono pliku: {file_path}")
    except Exception as e:
        raise Exception(f"Błąd odczytu pliku {file_path}: {e}")

def save_json(data, file_path):
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    except IOError as e:
        raise Exception(f"Nie można zapisać danych do pliku {file_path}. Szczegóły: {e}")
    except Exception as e:
        raise Exception(f"Błąd zapisu do pliku {file_path}: {e}")

def load_yaml(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return yaml.safe_load(file)
    except yaml.YAMLError as e:
        raise Exception(f"Plik {file_path} nie jest poprawnym plikiem YAML. Szczegóły: {e}")
    except FileNotFoundError:
        raise Exception(f"Nie znaleziono pliku: {file_path}")
    except Exception as e:
        raise Exception(f"Błąd odczytu pliku {file_path}: {e}")

def save_yaml(data, file_path):
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            yaml.dump(data, file, default_flow_style=False, allow_unicode=True)
    except IOError as e:
        raise Exception(f"Nie można zapisać danych do pliku {file_path}. Szczegóły: {e}")
    except Exception as e:
        raise Exception(f"Błąd zapisu do pliku {file_path}: {e}")

def load_xml(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return xmltodict.parse(file.read())
    except xml.parsers.expat.ExpatError as e:
        raise Exception(f"Plik {file_path} nie jest poprawnym plikiem XML. Szczegóły: {e}")
    except FileNotFoundError:
        raise Exception(f"Nie znaleziono pliku: {file_path}")
    except Exception as e:
        raise Exception(f"Błąd odczytu pliku {file_path}: {e}")

def save_xml(data, file_path):
    try:
        if not isinstance(data, dict) or len(data) != 1:
            xml_data = {'root': data}
        else:
            xml_data = data
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(xmltodict.unparse(xml_data, pretty=True))
    except IOError as e:
        raise Exception(f"Nie można zapisać danych do pliku {file_path}. Szczegóły: {e}")
    except Exception as e:
        raise Exception(f"Błąd zapisu do pliku {file_path}: {e}")

def run_conversion(input_file, output_file):
    """
    Główna logika konwersji, oddzielona od interfejsu (zarówno CLI jak i GUI)
    """
    _, input_ext = os.path.splitext(input_file)
    _, output_ext = os.path.splitext(output_file)

    if input_ext.lower() not in SUPPORTED_EXTENSIONS:
        raise Exception(f"Nieobsługiwany format pliku wejściowego: {input_ext}. Dozwolone: {SUPPORTED_EXTENSIONS}")
    if output_ext.lower() not in SUPPORTED_EXTENSIONS:
        raise Exception(f"Nieobsługiwany format pliku wyjściowego: {output_ext}. Dozwolone: {SUPPORTED_EXTENSIONS}")

    data = None

    if input_ext.lower() == '.json':
        data = load_json(input_file)
    elif input_ext.lower() in ['.yml', '.yaml']:
        data = load_yaml(input_file)
    elif input_ext.lower() == '.xml':
        data = load_xml(input_file)

    if data is not None:
        if output_ext.lower() == '.json':
            save_json(data, output_file)
        elif output_ext.lower() in ['.yml', '.yaml']:
            save_yaml(data, output_file)
        elif output_ext.lower() == '.xml':
            save_xml(data, output_file)


class ConversionWorker(QThread):
    """
    Klasa obsługująca asynchroniczne wykonywanie konwersji w tle.
    Chroni interfejs graficzny przed zacięciem podczas operacji I/O.
    """
    success = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, input_file, output_file):
        super().__init__()
        self.input_file = input_file
        self.output_file = output_file

    def run(self):
        try:
            run_conversion(self.input_file, self.output_file)
            self.success.emit(f"Konwersja zakończona pomyślnie!\nZapisano do:\n{self.output_file}")
        except Exception as e:
            self.error.emit(str(e))


def run_cli():
    """Uruchamia program w trybie konsolowym (wiersz poleceń)."""
    parser = argparse.ArgumentParser(description="Program do konwersji danych obsługujący formaty: .xml, .json i .yml (.yaml)")
    parser.add_argument("input_file", help="Ścieżka do pliku wejściowego")
    parser.add_argument("output_file", help="Ścieżka do pliku wyjściowego")
    args = parser.parse_args()

    try:
        run_conversion(args.input_file, args.output_file)
        print(f"[SUKCES] Pomyślnie przekonwertowano {args.input_file} na {args.output_file}")
    except Exception as e:
        print(f"[BŁĄD] {e}")
        sys.exit(1)


class ConverterWindow(QWidget):
    """Klasa definiująca wygląd i logikę okna interfejsu graficznego (UI)."""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Data Converter UI - Asynchroniczny")
        self.resize(450, 200)
        
        self.input_path = ""
        self.output_path = ""
        self.worker = None
        
        layout = QVBoxLayout()
        
        self.lbl_input = QLabel("Plik wejściowy: Nie wybrano")
        self.btn_input = QPushButton("Wybierz plik wejściowy")
        self.btn_input.clicked.connect(self.select_input)
        
        self.lbl_output = QLabel("Plik wyjściowy: Nie wybrano")
        self.btn_output = QPushButton("Wybierz plik wyjściowy")
        self.btn_output.clicked.connect(self.select_output)
        
        self.btn_convert = QPushButton("Konwertuj dane")
        self.btn_convert.setStyleSheet("font-weight: bold; padding: 10px;")
        self.btn_convert.clicked.connect(self.start_conversion)
        
        layout.addWidget(self.lbl_input)
        layout.addWidget(self.btn_input)
        layout.addSpacing(10)
        layout.addWidget(self.lbl_output)
        layout.addWidget(self.btn_output)
        layout.addSpacing(20)
        layout.addWidget(self.btn_convert)
        
        self.setLayout(layout)
        
    def select_input(self):
        path, _ = QFileDialog.getOpenFileName(self, "Wybierz plik wejściowy", "", "Supported Files (*.json *.yml *.yaml *.xml);;All Files (*.*)")
        if path:
            self.input_path = path
            self.lbl_input.setText(f"Plik wejściowy: {path}")
            
    def select_output(self):
        path, _ = QFileDialog.getSaveFileName(self, "Zapisz jako (podaj rozszerzenie)", "", "JSON (*.json);;YAML (*.yml *.yaml);;XML (*.xml)")
        if path:
            self.output_path = path
            self.lbl_output.setText(f"Plik wyjściowy: {path}")
            
    def start_conversion(self):
        if not self.input_path or not self.output_path:
            QMessageBox.warning(self, "Ostrzeżenie", "Wybierz najpierw plik wejściowy i plik wyjściowy!")
            return
        
        # Zabezpieczenie przycisku podczas pracy wielowątkowej
        self.btn_convert.setEnabled(False)
        self.btn_convert.setText("Konwertowanie...")
        
        # Konfiguracja i uruchomienie wątku w tle
        self.worker = ConversionWorker(self.input_path, self.output_path)
        self.worker.success.connect(self.on_conversion_success)
        self.worker.error.connect(self.on_conversion_error)
        self.worker.start()
        
    def on_conversion_success(self, message):
        self.btn_convert.setEnabled(True)
        self.btn_convert.setText("Konwertuj dane")
        QMessageBox.information(self, "Sukces", message)

    def on_conversion_error(self, message):
        self.btn_convert.setEnabled(True)
        self.btn_convert.setText("Konwertuj dane")
        QMessageBox.critical(self, "Błąd Konwersji", message)


def run_gui():
    """Uruchamia program w trybie okienkowym (UI)."""
    if 'PyQt5' not in sys.modules:
        print("[BŁĄD] Biblioteka PyQt5 nie jest zainstalowana. Uruchom program z argumentami lub zainstaluj PyQt5.")
        sys.exit(1)
        
    app = QApplication(sys.argv)
    window = ConverterWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_cli()
    else:
        run_gui()