# Moduł powitalny systemu AI
company_name = "Orbisys"
version = 0.1

print(f"Inicjalizacja systemu {company_name} v{version}...")

user_name = input("Podaj swoje imię, Założycielu: ")
energy_level = int(input("Jaki jest Twój poziom energii po zajęciach? (1-10): "))

if energy_level >= 7:
    print(f"Świetnie, {user_name}! Dziś budujemy zaawansowane moduły.")
elif energy_level >= 4:
    print(f"W porządku, {user_name}. Skupimy się na jednej konkretnej funkcji")
else:
    print(f"Niska energia, {user_name}. Zrobimy tylko krótki przegląd kodu i odpoczywamy.")
    
project_name = input("Jak się nazywa Twój nowy projekt? ")
budget = int(input("Jaki jest Twój budżet w dolarach? "))

if budget >= 1000:
    print(f"Projekt {project_name} zatwierdzony do fazy R&D,")
else:
    print(f"Projekt {project_name} wymaga optymalizacji kosztów.")
