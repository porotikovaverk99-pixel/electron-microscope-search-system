#!/usr/bin/env python3

import subprocess
import sys
import os
import argparse

def run_tests_with_coverage(test_path=None, test_name=None, generate_html=True):
    """
    Запускает тесты и генерирует отчет о покрытии указанных модулей.
    """
    coverage_modules = [
        "database.session",
        "utils.logger",
        "metadata.metadata",
        "importfromfile.importfromfile",
        "verification.verification",
        "exportinfile.exportinfile"
    ]
    command = [
        sys.executable, "-m", "pytest",
        *[f"--cov={module}" for module in coverage_modules],
        "--cov-report=term-missing",
    ]
    if test_path:
        command.append(test_path)
    if test_name:
        command.extend(["-k", test_name])
    if generate_html:
        command.append("--cov-report=html")
    print(f"Запуск тестов: {' '.join(command)}")
    print("=" * 60)
    result = subprocess.run(command)
    if generate_html and os.path.exists("htmlcov/index.html"):
        abs_path = os.path.abspath("htmlcov/index.html")
        print(f"\nHTML отчет coverage: file://{abs_path}")
    return result.returncode


def generate_coverage_report_only():
    """
    Генерирует отчет о покрытии без запуска тестов.
    """
    print("Генерация отчета coverage...")
    result_text = subprocess.run([
        sys.executable, "-m", "coverage", "report", "--show-missing"
    ])
    result_html = subprocess.run([
        sys.executable, "-m", "coverage", "html"
    ])
    if os.path.exists("htmlcov/index.html"):
        abs_path = os.path.abspath("htmlcov/index.html")
        print(f"HTML отчет coverage: file://{abs_path}")
    return result_text.returncode or result_html.returncode


def run_specific_test(test_file, test_name=None):
    """
    Запускает конкретный тест без coverage.
    """
    command = [sys.executable, "-m", "pytest", test_file, "-v"]
    if test_name:
        command.extend(["-k", test_name])
    print(f"Запуск теста: {' '.join(command)}")
    result = subprocess.run(command)
    return result.returncode


def main():
    """Основная функция обработки аргументов командной строки."""
    parser = argparse.ArgumentParser(description="Запуск тестов с coverage")
    parser.add_argument("test_path", nargs="?", help="Путь к тесту или директории")
    parser.add_argument("-k", "--test-name", help="Имя конкретного теста")
    parser.add_argument("--no-html", action="store_true", help="Не генерировать HTML отчет")
    parser.add_argument("--coverage-only", action="store_true", help="Только отчет coverage (без запуска тестов)")
    parser.add_argument("--no-coverage", action="store_true", help="Запустить тесты без coverage")
    args = parser.parse_args()
    if args.coverage_only:
        exit_code = generate_coverage_report_only()
    elif args.no_coverage:
        if args.test_path:
            exit_code = run_specific_test(args.test_path, args.test_name)
        else:
            print("Для --no-coverage необходимо указать путь к тесту")
            exit_code = 1
    else:
        exit_code = run_tests_with_coverage(
            test_path=args.test_path,
            test_name=args.test_name,
            generate_html=not args.no_html
        )
    sys.exit(exit_code)


if __name__ == "__main__":
    main()