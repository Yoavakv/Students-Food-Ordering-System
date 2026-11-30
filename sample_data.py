"""Independent, fictional fixtures for the portfolio demo (not course records)."""


def build_sample_data():
    faculties = {f"F{i}": f"Faculty {i}" for i in range(1, 7)}
    students = {i: {"first_name": "Student", "last_name": str(i),
                    "faculty": faculties[f"F{(i-1)%6+1}"]}
                for i in range(1, 26)}
    restaurants = {f"R{i}": {"name": f"Demo Kitchen {i}", "specialty": "Campus meals"}
                   for i in range(1, 11)}
    dishes = {f"D{i}": {"name": f"Meal {i}", "description": "Sample meal",
                         "restaurant_id": f"R{(i-1)//4+1}", "price": 8 + (i*3)%19}
              for i in range(1, 41)}
    orders = {}
    for i in range(1, 51):
        dish = dishes[f"D{(i*7-1)%40+1}"]
        orders[i] = {"restaurant_id": dish["restaurant_id"], "dish": dish["name"],
                     "student_id": (i-1)%25+1}
    return faculties, students, restaurants, dishes, orders
