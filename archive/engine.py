# Słownik reprezentujący jeden konkretny projekt (klucz: wartość)

project_alpha = {
    "name": "Orbisys Voice AI",
    "budget": 1500,
    "status": "W budowie"
}

project_beta = {
    "name": "Performative-AI",
    "budget": 400,
    "status": "w budowie"
}

all_projects = [project_alpha, project_beta]

for project in all_projects:
    print(f"Projekt: {project['name']}, Budżet: {project['budget']}, Status: {project['status']}")

# Definicja funkcji - tworzymy własną instrukcję, którą możemy wielokrotnie wywoływać
def evaluate_project(project_data):
    name = project_data["name"]
    budget = project_data["budget"]
    
    print(f"--- Raport dla: {name} ---")
    if budget >= 1000:
        return "Status: Priorytet wysoki (pełne finansowanie)"
    else:
        return "Status: Priorytet standardowy (tryb oszczędny)"
    
# Uruchomienie (wywołanie) funkcji
result = evaluate_project(project_alpha)
print(result)
result = evaluate_project(project_beta)
print(result)

