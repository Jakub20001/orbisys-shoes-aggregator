# Lista projektów firmy Orbisys
projects = ["Asystent AI", "System Audio", "Silnik rekomendacji"]

print("Aktualne portfolio Orbisys:")

# Pętla przechodzi po każdym elemencie na liście po kolei
for project in projects:
    print(f"- Analizuję moduł: {project}")
    
new_project = input("\nDodaj nowy projekt do bazy Orbisys: ")
projects.append(new_project)

print("\nZaktualizowana lista: ", projects)

costs = [250, 1200, 450]

for cost in costs:
    if cost > 500:
        print(f"Wysoki wydatek: {cost}$")
    else:
        print(f"Koszt w normie: {cost}$")
    