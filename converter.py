import argparse
import os
import sys
import json
import yaml
import xmltodict
import xml.parsers.expat

# Wspierane formaty zgodnie z dokumentacją projektu
SUPPORTED_EXTENSIONS = ['.xml', '.json', '.yml', '.yaml']

def parse_arguments():
    """
    Konfiguracja parsera argumentów wiersza poleceń.
    Zwraca ścieżki do pliku wejściowego i wyjściowego.
    """
    parser = argparse.ArgumentParser(
        description="Program do konwersji danych obsługujący formaty: .xml, .json i .yml (.yaml)"
    )
    parser.add_argument(
        "input_file", 
        help="Ścieżka do pliku wejściowego (np. plik.json)"
    )
    parser.add_argument(
        "output_file", 
        help="Ścieżka do pliku wyjściowego (np. plik.xml)"
    )

    args = parser.parse_args()

    # Walidacja rozszerzeń
    _, input_ext = os.path.splitext(args.input_file)
    _, output_ext = os.path.splitext(args.output_file)

    if input_ext.lower() not in SUPPORTED_EXTENSIONS:
        print(f"[BŁĄD] Nieobsługiwany format pliku wejściowego: {input_ext}")
        print(f"Obsługiwane formaty: {', '.join(SUPPORTED_EXTENSIONS)}")
        sys.exit(1)

    if output_ext.lower() not in SUPPORTED_EXTENSIONS:
        print(f"[BŁĄD] Nieobsługiwany format pliku wyjściowego: {output_ext}")
        print(f"Obsługiwane formaty: {', '.join(SUPPORTED_EXTENSIONS)}")
        sys.exit(1)

    return args.input_file, args.output_file

def load_json(file_path):
    """
    Wczytuje dane z pliku JSON i weryfikuje jego składnię.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            return data
    except json.JSONDecodeError as e:
        print(f"[BŁĄD SKŁADNI] Plik {file_path} nie jest poprawnym plikiem JSON.")
        print(f"Szczegóły błędu: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"[BŁĄD] Nie znaleziono pliku: {file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"[BŁĄD] Wystąpił nieoczekiwany błąd podczas odczytu pliku {file_path}: {e}")
        sys.exit(1)

def save_json(data, file_path):
    """
    Zapisuje dane z obiektu (słownika/listy) do pliku w formacie JSON.
    """
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    except IOError as e:
        print(f"[BŁĄD ZAPISU] Nie można zapisać danych do pliku {file_path}.")
        print(f"Szczegóły błędu: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[BŁĄD] Wystąpił nieoczekiwany błąd podczas zapisu do pliku {file_path}: {e}")
        sys.exit(1)

def load_yaml(file_path):
    """
    Wczytuje dane z pliku YAML i weryfikuje jego składnię.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = yaml.safe_load(file)
            return data
    except yaml.YAMLError as e:
        print(f"[BŁĄD SKŁADNI] Plik {file_path} nie jest poprawnym plikiem YAML.")
        print(f"Szczegóły błędu:\n{e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"[BŁĄD] Nie znaleziono pliku: {file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"[BŁĄD] Wystąpił nieoczekiwany błąd podczas odczytu pliku {file_path}: {e}")
        sys.exit(1)

def save_yaml(data, file_path):
    """
    Zapisuje dane z obiektu (słownika/listy) do pliku w formacie YAML.
    """
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            yaml.dump(data, file, default_flow_style=False, allow_unicode=True)
    except IOError as e:
        print(f"[BŁĄD ZAPISU] Nie można zapisać danych do pliku {file_path}.")
        print(f"Szczegóły błędu: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[BŁĄD] Wystąpił nieoczekiwany błąd podczas zapisu do pliku {file_path}: {e}")
        sys.exit(1)

def load_xml(file_path):
    """
    Wczytuje dane z pliku XML i weryfikuje jego składnię.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = xmltodict.parse(file.read())
            return data
    except xml.parsers.expat.ExpatError as e:
        print(f"[BŁĄD SKŁADNI] Plik {file_path} nie jest poprawnym plikiem XML.")
        print(f"Szczegóły błędu: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"[BŁĄD] Nie znaleziono pliku: {file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"[BŁĄD] Wystąpił nieoczekiwany błąd podczas odczytu pliku {file_path}: {e}")
        sys.exit(1)

def save_xml(data, file_path):
    """
    Zapisuje dane z obiektu (słownika/listy) do pliku w formacie XML.
    Wymaga opakowania danych w jeden znacznik nadrzędny, jeśli struktura tego nie posiada.
    """
    try:
        # Zabezpieczenie struktury XML (wymagany dokładnie jeden węzeł główny)
        if not isinstance(data, dict) or len(data) != 1:
            xml_data = {'root': data}
        else:
            xml_data = data

        with open(file_path, 'w', encoding='utf-8') as file:
            # pretty=True dba o wizualne ułożenie i wcięcia znaczników w pliku
            file.write(xmltodict.unparse(xml_data, pretty=True))
    except IOError as e:
        print(f"[BŁĄD ZAPISU] Nie można zapisać danych do pliku {file_path}.")
        print(f"Szczegóły błędu: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[BŁĄD] Wystąpił nieoczekiwany błąd podczas zapisu do pliku {file_path}: {e}")
        sys.exit(1)

def main():
    input_file, output_file = parse_arguments()
    print("[INFO] Sukces! Pomyślnie sparsowano argumenty:")
    print(f"  - Plik wejściowy: {input_file}")
    print(f"  - Plik wyjściowy: {output_file}")
    
    _, input_ext = os.path.splitext(input_file)
    _, output_ext = os.path.splitext(output_file)
    
    # Zmienna przechowująca wczytane dane z pliku wejściowego
    data = None
    
    # Wczytywanie w zależności od rozszerzenia pliku wejściowego
    if input_ext.lower() == '.json':
        print("[INFO] Rozpoznano plik wejściowy jako JSON. Rozpoczynam wczytywanie...")
        data = load_json(input_file)
        print("[INFO] Pomyślnie wczytano dane z pliku JSON do obiektu w pamięci.")
    elif input_ext.lower() in ['.yml', '.yaml']:
        print(f"[INFO] Rozpoznano plik wejściowy jako YAML ({input_ext}). Rozpoczynam wczytywanie...")
        data = load_yaml(input_file)
        print("[INFO] Pomyślnie wczytano dane z pliku YAML do obiektu w pamięci.")
    elif input_ext.lower() == '.xml':
        print("[INFO] Rozpoznano plik wejściowy jako XML. Rozpoczynam wczytywanie...")
        data = load_xml(input_file)
        print("[INFO] Pomyślnie wczytano dane z pliku XML do obiektu w pamięci.")
    else:
        print(f"[INFO] Funkcja wczytywania dla formatu {input_ext} nie jest jeszcze zaimplementowana.")

    # Zapisywanie w zależności od rozszerzenia pliku wyjściowego
    if data is not None:
        if output_ext.lower() == '.json':
            print("[INFO] Rozpoznano plik wyjściowy jako JSON. Rozpoczynam zapis...")
            save_json(data, output_file)
            print(f"[INFO] Pomyślnie zapisano dane do pliku: {output_file}")
        elif output_ext.lower() in ['.yml', '.yaml']:
            print(f"[INFO] Rozpoznano plik wyjściowy jako YAML ({output_ext}). Rozpoczynam zapis...")
            save_yaml(data, output_file)
            print(f"[INFO] Pomyślnie zapisano dane do pliku: {output_file}")
        elif output_ext.lower() == '.xml':
            print("[INFO] Rozpoznano plik wyjściowy jako XML. Rozpoczynam zapis...")
            save_xml(data, output_file)
            print(f"[INFO] Pomyślnie zapisano dane do pliku: {output_file}")
        else:
            print(f"[INFO] Funkcja zapisu dla formatu {output_ext} nie jest jeszcze zaimplementowana.")

if __name__ == "__main__":
    main()