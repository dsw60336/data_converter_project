import argparse
import os
import sys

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

def main():
    input_file, output_file = parse_arguments()
    print("[INFO] Sukces! Pomyślnie sparsowano argumenty:")
    print(f"  - Plik wejściowy: {input_file}")
    print(f"  - Plik wyjściowy: {output_file}")

if __name__ == "__main__":
    main()