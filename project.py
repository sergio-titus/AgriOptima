import math
import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint


FERTILIZER_CATALOGUE = {
    "A": {"name": "Urea", "N": 46, "P2O5": 0, "K2O": 0},
    "B": {"name": "DAP", "N": 18, "P2O5": 46, "K2O": 0},
    "C": {"name": "MOP", "N": 0, "P2O5": 0, "K2O": 60},
    "D": {"name": "NPK 17-17-17", "N": 17, "P2O5": 17, "K2O": 17},
    "E": {"name": "CAN", "N": 26, "P2O5": 0, "K2O": 0},
    "F": {"name": "TSP", "N": 0, "P2O5": 46, "K2O": 0}
}


def validate_fertilizer(name, n, p, k, bag_weight, bag_price):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Fertilizer name cannot be empty.")

    values = [n, p, k, bag_weight, bag_price]

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Fertilizer values must be finite numbers.")

    if any(value < 0 or value > 100 for value in [n, p, k]):
        raise ValueError("Nutrient percentages must be between 0 and 100.")

    if bag_weight <= 0:
        raise ValueError("Package weight must be greater than zero.")

    if bag_price < 0:
        raise ValueError("Package price cannot be negative.")

    return True


def calculate_fertilizer_cost(bag_weight, bag_price):
    if not math.isfinite(bag_weight) or bag_weight <= 0:
        raise ValueError("Package weight must be greater than zero.")

    if not math.isfinite(bag_price) or bag_price < 0:
        raise ValueError("Package price cannot be negative.")

    return bag_price / bag_weight


def calculate_nutrient_requirements(area, n_rate, p_rate, k_rate):
    values = [area, n_rate, p_rate, k_rate]

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Values must be finite numbers.")

    if area <= 0:
        raise ValueError("Farm area must be greater than zero.")

    if any(rate < 0 for rate in [n_rate, p_rate, k_rate]):
        raise ValueError("Nutrient requirements cannot be negative.")

    return {
        "N": area * n_rate,
        "P2O5": area * p_rate,
        "K2O": area * k_rate
    }


def get_float(prompt, minimum=None, maximum=None, exclusive_min=False):
    while True:
        try:
            value = float(input(prompt))

            if not math.isfinite(value):
                print("Please enter a finite number.")
                continue

            if minimum is not None:
                if exclusive_min and value <= minimum:
                    print(f"Value must be greater than {minimum}.")
                    continue
                elif not exclusive_min and value < minimum:
                    print(f"Value must be at least {minimum}.")
                    continue

            if maximum is not None and value > maximum:
                print(f"Value cannot exceed {maximum}.")
                continue

            return value

        except ValueError:
            print("Invalid input. Please enter a number.")


def get_integer(prompt, minimum, maximum):
    while True:
        try:
            value = int(input(prompt))

            if minimum <= value <= maximum:
                return value

            print(f"Enter a number between {minimum} and {maximum}.")

        except ValueError:
            print("Invalid input. Please enter a whole number.")


def collect_fertilizers():
    fertilizers = []
    selected_codes = set()
    selected_names = set()

    print("\n========== FERTILIZER CATALOGUE ==========")
    print("Nutrient composition (% by mass)\n")

    print(
        f"{'Code':<6}"
        f"{'Fertilizer':<20}"
        f"{'N':>8}"
        f"{'P2O5':>8}"
        f"{'K2O':>8}"
    )

    print("-" * 50)

    for code, fertilizer in FERTILIZER_CATALOGUE.items():
        print(
            f"{code:<6}"
            f"{fertilizer['name']:<20}"
            f"{fertilizer['N']:>8.1f}"
            f"{fertilizer['P2O5']:>8.1f}"
            f"{fertilizer['K2O']:>8.1f}"
        )

    print("-" * 50)
    print("O. Other (Custom fertilizer)")
    print("==========================================")

    number = get_integer("How many fertilizer types do you want to compare? ", 1, 20)

    for i in range(number):
        print(f"\n--- Fertilizer {i + 1} ---")

        while True:
            choice = input("Select a fertilizer: ").strip().upper()

            if choice == "O":
                name = input("Enter fertilizer name: ").strip()

                if not name:
                    print("Fertilizer name cannot be empty.")
                    continue

                if name.casefold() in selected_names:
                    print("This fertilizer has already been selected.")
                    continue

                print("\nEnter nutrient composition (% by mass).")

                n = get_float("Nitrogen (N) %: ", 0, 100)
                p = get_float("Phosphorus (P2O5) %: ", 0, 100)
                k = get_float("Potassium (K2O) %: ", 0, 100)

            elif choice in FERTILIZER_CATALOGUE:
                if choice in selected_codes:
                    print("This fertilizer has already been selected.")
                    continue

                selected = FERTILIZER_CATALOGUE[choice]

                name = selected["name"]
                n = selected["N"]
                p = selected["P2O5"]
                k = selected["K2O"]

                print(f"\nSelected: {name}")
                print(f"N: {n}% | P2O5: {p}% | K2O: {k}%")

            else:
                print("Invalid selection. Please try again.")
                continue

            if name.casefold() in selected_names:
                print("This fertilizer has already been selected.")
                continue

            bag_weight = get_float("Standard package weight (kg): ", minimum=0, exclusive_min=True)
            bag_price = get_float("Price per package: ", minimum=0)

            validate_fertilizer(name, n, p, k, bag_weight, bag_price)

            fertilizers.append({
                "name": name,
                "N": n,
                "P2O5": p,
                "K2O": k,
                "bag_weight": bag_weight,
                "bag_price": bag_price
            })

            selected_names.add(name.casefold())

            if choice != "O":
                selected_codes.add(choice)

            break

    return fertilizers


def select_purchase_mode():
    print("\n========== PURCHASING METHOD ==========")
    print("1. Exact quantity (purchase by kg)")
    print("2. Whole bags only")
    print("=======================================")

    return get_integer("Select purchasing method: ", 1, 2)


def optimize_fertilizers(fertilizers, requirements, maximum_requirements, purchase_mode):
    if not fertilizers:
        raise ValueError("At least one fertilizer must be provided.")

    nutrients = ["N", "P2O5", "K2O"]

    if purchase_mode not in [1, 2]:
        raise ValueError("Invalid purchasing method.")

    for nutrient in nutrients:
        if nutrient not in requirements or nutrient not in maximum_requirements:
            raise ValueError(f"Missing requirement for {nutrient}.")

        minimum = requirements[nutrient]
        maximum = maximum_requirements[nutrient]

        if not math.isfinite(minimum) or minimum < 0:
            raise ValueError("Minimum requirements must be non-negative.")

        if not math.isfinite(maximum) or maximum < minimum:
            raise ValueError(
                f"Maximum {nutrient} requirement must be "
                "greater than or equal to its minimum."
            )

    for fertilizer in fertilizers:
        validate_fertilizer(
            fertilizer["name"],
            fertilizer["N"],
            fertilizer["P2O5"],
            fertilizer["K2O"],
            fertilizer["bag_weight"],
            fertilizer["bag_price"]
        )

    if purchase_mode == 1:
        costs = [
            calculate_fertilizer_cost(fertilizer["bag_weight"], fertilizer["bag_price"])
            for fertilizer in fertilizers
        ]

        nutrient_matrix = [
            [
                fertilizer[nutrient] / 100
                for fertilizer in fertilizers
            ]
            for nutrient in nutrients
        ]

        result = linprog(
            c=costs,
            A_ub=np.vstack([-np.array(nutrient_matrix), np.array(nutrient_matrix)]),
            b_ub=np.array([
                *[-requirements[nutrient] for nutrient in nutrients],
                *[maximum_requirements[nutrient] for nutrient in nutrients]
            ]),
            bounds=[(0, None)] * len(fertilizers),
            method="highs"
        )

    else:
        costs = [
            fertilizer["bag_price"]
            for fertilizer in fertilizers
        ]

        nutrient_matrix = [
            [
                fertilizer[nutrient] / 100 * fertilizer["bag_weight"]
                for fertilizer in fertilizers
            ]
            for nutrient in nutrients
        ]

        result = milp(
            c=np.array(costs),
            integrality=np.ones(len(fertilizers)),
            bounds=Bounds(np.zeros(len(fertilizers)), np.full(len(fertilizers), np.inf)),
            constraints=LinearConstraint(
                np.array(nutrient_matrix),
                np.array([requirements[nutrient] for nutrient in nutrients]),
                np.array([maximum_requirements[nutrient] for nutrient in nutrients])
            )
        )

    if not result.success:
        raise ValueError("Optimization failed: " + result.message)

    if purchase_mode == 1:
        quantities = {
            fertilizer["name"]: float(quantity)
            for fertilizer, quantity in zip(fertilizers, result.x)
        }

        bags = None

    else:
        bags = {
            fertilizer["name"]: int(round(quantity))
            for fertilizer, quantity in zip(fertilizers, result.x)
        }

        quantities = {
            fertilizer["name"]: bags[fertilizer["name"]] * fertilizer["bag_weight"]
            for fertilizer in fertilizers
        }

    nutrient_supply = {}

    for nutrient, row in zip(nutrients, nutrient_matrix):
        nutrient_supply[nutrient] = sum(
            coefficient * quantity
            for coefficient, quantity in zip(row, result.x)
        )

    return {
        "purchase_mode": purchase_mode,
        "bags": bags,
        "quantities": quantities,
        "total_cost": float(result.fun),
        "nutrient_supply": nutrient_supply
    }


def main():
    print("\n==========================================")
    print("              AGRIOPTIMA")
    print("     SMART FERTILIZER OPTIMIZATION")
    print("==========================================")

    print("\nFARM INFORMATION")

    farm_area = get_float("Enter farm area (hectares): ", minimum=0, exclusive_min=True)

    print("\nEnter recommended nutrient application rates per hectare.")
    print("Use agronomist-approved rates in kg/ha.")

    n_rate = get_float("Minimum nitrogen (N) kg/ha: ", minimum=0)
    p_rate = get_float("Minimum phosphorus (P2O5) kg/ha: ", minimum=0)
    k_rate = get_float("Minimum potassium (K2O) kg/ha: ", minimum=0)

    n_max_rate = get_float("Maximum nitrogen (N) kg/ha: ", minimum=n_rate)
    p_max_rate = get_float("Maximum phosphorus (P2O5) kg/ha: ", minimum=p_rate)
    k_max_rate = get_float("Maximum potassium (K2O) kg/ha: ", minimum=k_rate)

    requirements = calculate_nutrient_requirements(farm_area, n_rate, p_rate, k_rate)
    maximum_requirements = calculate_nutrient_requirements(farm_area, n_max_rate, p_max_rate, k_max_rate)

    print("\nTOTAL NUTRIENT REQUIREMENTS")

    for nutrient in ["N", "P2O5", "K2O"]:
        print(
            f"{nutrient}: {requirements[nutrient]:.2f} kg minimum "
            f"- {maximum_requirements[nutrient]:.2f} kg maximum"
        )

    fertilizers = collect_fertilizers()
    purchase_mode = select_purchase_mode()

    print("\nOptimizing fertilizer combination...")

    try:
        result = optimize_fertilizers(fertilizers, requirements, maximum_requirements, purchase_mode)

    except ValueError as error:
        print(f"\nUnable to optimize: {error}")
        return

    print("\n========== OPTIMIZATION RESULTS ==========")

    if purchase_mode == 1:
        print("\nRecommended exact fertilizer quantities:")

        for name, quantity in result["quantities"].items():
            print(f"{name}: {quantity:.2f} kg")

    else:
        print("\nRecommended whole-bag purchases:")

        for fertilizer in fertilizers:
            name = fertilizer["name"]
            bags = result["bags"][name]
            quantity = result["quantities"][name]

            print(f"{name}: {bags} bag(s) ({quantity:.2f} kg total)")

    print("\nNUTRIENT SUPPLY")

    for nutrient, supplied in result["nutrient_supply"].items():
        minimum = requirements[nutrient]
        maximum = maximum_requirements[nutrient]

        surplus = supplied - minimum

        print(
            f"{nutrient}: {supplied:.2f} kg | "
            f"Minimum: {minimum:.2f} kg | "
            f"Maximum: {maximum:.2f} kg | "
            f"Surplus: {surplus:.2f} kg"
        )

    print("\n------------------------------------------")
    print(f"Estimated total cost: {result['total_cost']:.2f}")
    print("------------------------------------------")

    print("\nThank you for using AgriOptima!")


if __name__ == "__main__":
    main()
