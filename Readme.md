# CS50P Final Project

# AgriOptima – Smart Fertilizer Optimization System

**Video Demo:** (https://youtu.be/70PEcaCy4go)

## Description

I developed AgriOptima as my final project for CS50's Introduction to Programming with Python (CS50P). It is a Python-based fertilizer optimization system designed to help farmers identify cost-effective combinations of fertilizers that satisfy specified crop nutrient requirements.

Fertilizer selection involves comparing products with different nutrient compositions, package weights, and prices. I wanted to apply Python programming and mathematical optimization to this agricultural challenge by developing a tool that calculates nutrient requirements and determines an economical fertilizer combination.

AgriOptima allows users to enter their farm area, recommended nutrient application rates, fertilizer compositions, package weights, and prices. Based on this information, the system calculates the total nutrient requirements for the farm and identifies a minimum-cost fertilizer combination that satisfies the specified nutrient limits.

## Features

- Calculates total nitrogen (N), phosphorus (P₂O₅), and potassium (K₂O) requirements based on farm area.
- Includes a built-in fertilizer catalogue featuring Urea, DAP, MOP, NPK 17-17-17, CAN, and TSP.
- Allows users to register custom fertilizers by entering their names and nutrient compositions.
- Accepts user-defined fertilizer package weights and prices.
- Provides two purchasing methods:
  - **Exact quantity:** Calculates the required fertilizer quantities in kilograms, assuming the supplier sells by weight.
  - **Whole bags:** Determines the number of complete fertilizer bags required.
- Applies minimum and maximum nutrient supply constraints.
- Minimizes total fertilizer purchase cost using mathematical optimization.
- Displays optimized fertilizer quantities, nutrient supply, surplus, and estimated total cost.
- Validates user inputs to ensure that calculations use valid values.

## Optimization Methodology

I implemented mathematical optimization to minimize fertilizer purchase costs while satisfying the nutrient requirements entered by the user.

The system considers three primary nutrients:

- Nitrogen (N)
- Phosphorus (P₂O₅)
- Potassium (K₂O)

First, AgriOptima calculates the total nutrient requirements for the farm using the following formula:

$$
\text{Total nutrient requirement (kg)}
=
\text{Farm area (ha)}
\times
\text{Application rate (kg/ha)}
$$

I implemented two optimization approaches to support the different purchasing methods.

### 1. Exact-Quantity Optimization

For exact-quantity purchases, I used Linear Programming through SciPy's `linprog` function.

The decision variables represent the quantity of each fertilizer in kilograms. The algorithm minimizes the total cost while ensuring that the nutrient supply remains within the specified minimum and maximum limits.

### 2. Whole-Bag Optimization

For whole-bag purchases, I used Mixed-Integer Linear Programming through SciPy's `milp` function.

The decision variables represent the number of fertilizer bags purchased. Each variable must be a non-negative integer, ensuring that the optimization produces complete-bag purchases.

Both approaches use the same nutrient constraints and cost-minimization objective.

When the available fertilizers cannot satisfy the specified constraints, AgriOptima reports that no feasible solution exists.

## Project Structure

```text
AgriOptima/
│
├── project.py
├── test_project.py
├── requirements.txt
└── README.md
```
- **project.py:** Contains the main application, fertilizer catalogue, input validation, nutrient calculations, and optimization algorithms.
- **test_project.py:** Contains automated tests for the application's main functions.
- **requirements.txt:** Lists the Python dependencies required to run the application and tests.
- **README.md:** Documents the project, its functionality, and instructions for installation and use.

## Technologies and Dependencies

- **Python 3** – Main programming language.
- **SciPy** – Provides Linear Programming and Mixed-Integer Linear Programming optimization functions.
- **NumPy** – Supports numerical arrays and optimization data structures.
- **pytest** – Used for automated testing.

## Installation

Install the required Python modules by executing:

```bash
pip install -r requirements.txt
```

## Running AgriOptima

Start the application using:

```bash
python project.py
```

The program guides the user through the following steps:

1. Enter the farm area in hectares.
2. Enter minimum and maximum nutrient application rates per hectare.
3. Select fertilizers from the built-in catalogue or register custom fertilizers.
4. Enter fertilizer package weights and prices.
5. Choose the preferred purchasing method.
6. View the optimized fertilizer quantities, nutrient supply, and estimated total cost.

## Testing
Run the tests using:

```bash
python -m pytest test_project.py
```
## Disclaimer

AgriOptima is an educational mathematical optimization project. Its results depend on the accuracy of the information entered by the user. Nutrient application rates should be obtained from appropriate agronomic recommendations, and fertilizer compositions should be verified against product labels.

## Author

**Koffi Titus Sergio Aglin**
