import logging
from pycalphad import Database
from pycalphad import variables as v
from pycalphad.core.equilibrium import equilibrium  # Импортируем функцию equilibrium

# Настройка логирования
logging.basicConfig(level=logging.DEBUG, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

# Параметры
components = ['SI', 'CR', 'CO']  # Компоненты для фильтрации
min_components = 2  # Минимальное количество совпадений для фазы
output_file = 'output_report_details.txt'  # Название файла отчета
tdb_file = 'db/multicomponent-databases/COST507.pycalphad.tdb'  # Путь к файлу базы данных
temperature = 300  # Температура в Кельвинах, передаваемая в расчет

def extract_details_for_one_phase(tdb_file, phase_name, temperature):
    # Открываем TDB файл
    db = Database(tdb_file)

    # Проверка фаз в базе данных
    logging.info(f"Доступные фазы в базе данных: {list(db.phases.keys())}")
    
    # Получаем фазу по имени
    phase = db.phases.get(phase_name)
    if not phase:
        logging.error(f"Фаза {phase_name} не найдена в базе данных.")
        return

    # Диагностика фазы
    logging.info(f"Обрабатываем фазу: {phase_name}")

    # Извлекаем компоненты фазы
    elems_in_phase = set()
    phase_components = get_phase_components(phase)
    for comp in phase_components:
        elems_in_phase.add(comp)
    logging.info(f"Фаза {phase_name}: Компоненты: {', '.join(elems_in_phase)}")

    # Извлечение термодинамических параметров фазы
    extract_thermodynamic_properties(db, phase_name, temperature)

def get_phase_components(phase):
    """
    Функция для извлечения компонентов фазы.
    Используем атрибут 'constituents' вместо 'composition'.
    """
    logging.debug(f"Обработка фазы: {phase} ")

    # Проверяем наличие атрибута constituents
    if hasattr(phase, 'constituents'):
        const_sets = phase.constituents
        elems_in_phase = set()
        for sub in const_sets:
            # Если компонент в виде frozenset, то извлекаем его элементы
            if isinstance(sub, frozenset):
                for s in sub:
                    if s != "VA":  # Исключаем атомные виды
                        elems_in_phase.add(str(s))
        logging.debug(f"Фаза {phase} содержит атрибут 'constituents', извлечены компоненты: {elems_in_phase}")
        return list(elems_in_phase)

    # Если фаза не содержит нужных атрибутов, выводим предупреждение и возвращаем пустой список
    logging.warning(f"Фаза {phase} не содержит атрибутов 'composition' или 'constituents'. Структура фазы: {dir(phase)}")
    return []

def extract_thermodynamic_properties(db, phase_name, temperature):
    """
    Функция для извлечения термодинамических свойств фазы, таких как энтальпию, энтропию, энергия Гиббса, свободная энергия и другие параметры.
    """
    logging.debug(f"Извлекаем термодинамические свойства для фазы: {phase_name}")

    # Получаем фазу из базы данных по имени
    phase = db.phases.get(phase_name)

    # Формируем композицию в виде словаря (компоненты и их концентрации)
    composition = {v.Component(comp): 1.0 for comp in phase.constituents[0]}  # Используем first constituent

    # Подготовка параметров для расчета равновесного состояния
    conditions = {v.T: temperature}  # Условия расчета (температура)

    try:
        # Используем метод equilibrium из pycalphad.core.equilibrium для расчета термодинамических свойств
        results = equilibrium(db, comps=list(composition.keys()), phases=[phase_name], conditions=conditions)

        gibbs_energy = results.G    # Энергия Гиббса
        logging.info(f"Энергия Гиббса фазы {phase_name} при {temperature}K: {gibbs_energy}")

        enthalpy = results.H    # Энтальпия
        logging.info(f"Энтальпия фазы {phase_name} при {temperature}K: {enthalpy}")

        entropy = results.S    # Энтропия
        logging.info(f"Энтропия фазы {phase_name} при {temperature}K: {entropy}")

        # Дополнительные параметры, такие как плотность и свободная энергия
        density = results.density
        logging.info(f"Плотность фазы {phase_name} при {temperature}K: {density}")
        
    except Exception as e:
        logging.error(f"Ошибка при извлечении термодинамических свойств для фазы {phase_name}: {e}")
        raise  # Повторно генерируем исключение, чтобы можно было отследить ошибку

# Пример использования:
if __name__ == "__main__":
    # Здесь замените "CR5SI3" на имя фазы, для которой вы хотите извлечь параметры
    extract_details_for_one_phase(tdb_file, "CR5SI3", temperature)
