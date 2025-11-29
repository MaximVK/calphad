from mp_api.client import MPRester
import pandas as pd

# Ваш API-ключ
API_KEY = "HTG5X21OEdoRHI9TeMRkP2LIEO5l82d9"  # если не задан в env

# Химическая система
chemsys = ["Cr", "Co", "Si"]

with MPRester(API_KEY) as mpr:
    # Запрос всех соединений, содержащих Cr, Co и/или Si, с полными данными
    docs = mpr.materials.search(
        elements=chemsys,
        fields=[
            "material_id", "formula_pretty", "volume", "density", "density_atomic", 
            "symmetry", "structure", "warnings", "last_updated", "origins", "composition"
        ]
    )

# Преобразуем полученные данные в DataFrame
df = pd.DataFrame([{
        "mpid": doc.material_id,
        "formula": doc.formula_pretty,
        "volume": doc.volume,
        "density": doc.density,
        "density_atomic": doc.density_atomic,
        "symmetry": doc.symmetry,
        "structure": doc.structure,
        "warnings": doc.warnings,
        "last_updated": doc.last_updated,
        "origins": doc.origins,
        "composition": doc.composition
    } for doc in docs])

# Фильтруем — оставляем только те материалы, где формула содержит все три элемента: Cr, Co и Si
mask = df["formula"].str.contains("Cr") & df["formula"].str.contains("Co") & df["formula"].str.contains("Si")
df_ternary = df[mask].reset_index(drop=True)

# Сохраняем результат в CSV файл с аккуратным форматированием
df_ternary.to_csv("cr_co_si_materials.csv", index=False)

# Печатаем, что файл создан
print("The results have been saved to 'cr_co_si_materials.csv'.")
