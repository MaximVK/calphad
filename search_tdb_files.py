import os
from pycalphad import Database

# Заданные компоненты и минимальное количество совпадений
components = ['SI', 'CR', 'CO']  # Это можно менять
min_components = 2  # Минимальное количество компонентов для вывода (по умолчанию 1)
output_file = 'output_report.txt'  # Название файла отчета
directory = 'db'  # Путь к директории с файлами

# Функция для извлечения фаз из файла .tdb с отладочными выводами
def extract_phases_from_tdb(tdb_file, components, min_components):
    try:
        # Загружаем базу данных из .tdb файла с помощью pycalphad
        db = Database(tdb_file)
        
        # Печатаем все фазы и их компоненты для диагностики
        print(f"Фазы в файле {tdb_file}:")
        for ph_name, ph_obj in db.phases.items():
            print(f"  Фаза: {ph_name}")
            # Печатаем компоненты фазы
            const_sets = ph_obj.constituents
            elems_in_phase = set()
            for sub in const_sets:
                for s in sub:
                    if s != "VA":  # Исключаем атомные виды
                        # Преобразуем компоненты (Species) в строку
                        elems_in_phase.add(str(s))
            print(f"    Компоненты: {', '.join(elems_in_phase)}")
        
        # Теперь фильтруем фазы по компонентам
        filtered_phases = {}
        target_elems = set(components)
        
        # Группировка фаз по количеству совпадений с компонентами из списка
        phase_groups = {}
        
        for ph_name, ph_obj in db.phases.items():
            const_sets = ph_obj.constituents  # Подрешетки фазы
            elems_in_phase = set()
            for sub in const_sets:
                for s in sub:
                    if s != "VA":  # Исключаем атомные виды
                        elems_in_phase.add(str(s))

            # Считаем количество совпадений с target_elems
            inter = elems_in_phase & target_elems
            match_count = len(inter)
            
            if match_count >= min_components:  # Если совпадений больше или равно min_components
                # Группируем фазы по количеству совпадений
                match_key = tuple(sorted(inter))
                if match_key not in phase_groups:
                    phase_groups[match_key] = []
                phase_groups[match_key].append((ph_name, sorted(elems_in_phase)))
        
        # Сортируем группы по убыванию количества совпадений (сначала те, у которых больше компонентов)
        sorted_groups = sorted(phase_groups.items(), key=lambda x: len(x[0]), reverse=True)
        
        # Если фазы найдены, возвращаем отсортированные данные
        if sorted_groups:
            return sorted_groups
        else:
            return None
    except Exception as e:
        # Если возникла ошибка при чтении файла, выводим ошибку в отчет
        print(f"Ошибка при чтении файла {tdb_file}: {e}")
        return None

# Функция для рекурсивного обхода всех .tdb файлов в директории
def process_directory(directory, components, min_components, output_file):
    files_with_phases = []  # Список для хранения файлов и их фаз
    files_with_errors = []  # Список для хранения файлов с ошибками
    
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(".tdb"):  # Обрабатываем только .tdb файлы
                tdb_file = os.path.join(root, file)
                print(f"Обрабатываем файл: {tdb_file}")
                
                # Извлекаем фазы для каждого файла
                sorted_groups = extract_phases_from_tdb(tdb_file, components, min_components)
                
                if sorted_groups is not None:
                    files_with_phases.append((tdb_file, sorted_groups))
                else:
                    files_with_errors.append(tdb_file)
    
    # Сортируем файлы с фазами по количеству найденных компонентов (группы с наибольшим количеством компонент идут первыми)
    files_with_phases.sort(key=lambda x: len(x[1][0][0]) if x[1] else 0, reverse=True)
    
    # Записываем в отчет
    with open(output_file, 'w') as report:
        for tdb_file, sorted_groups in files_with_phases:
            report.write(f"\nТDB файл: {tdb_file}\n")
            if sorted_groups:
                for match_key, phases in sorted_groups:
                    report.write(f"\nФазы с {match_key} компонентами из {components}:\n")
                    for phase, comps in phases:
                        report.write(f"  Фаза: {phase}, Компоненты: {', '.join(comps)}\n")
            else:
                report.write("  Фазы для заданных компонентов не найдены.\n")
        
        # Записываем файлы с ошибками
        if files_with_errors:
            report.write("\nФайлы с ошибками при чтении:\n")
            for error_file in files_with_errors:
                report.write(f"  {error_file}\n")
    
    print(f"Отчет сохранен в файл: {output_file}")

# Вызов функции для обработки директории
process_directory(directory, components, min_components, output_file)

print(f"Отчет сохранен в файл: {output_file}")
