import re

def integration(expr, variable):
    valid_chars = variable + '+->*/^'
    for char in expr:
        if char not in valid_chars or char.isalnum():
            return 'Invalid characters in the expression'
    METHODS = [power_rule, integration_by_parts, integration_by_substitution_auto, partial_fractions, integration_by_substitution, integration_sin_cos, integrate_terms]
    method = find_integration_method(expr, variable, METHODS)
    if method is None:
        return 'Integration method not found'
    result = main_integration(expr, variable)
    return result

def power_rule(expr, variable):
    # Check if the expression is a simple power of variable
    regex = f'^\\d*{variable}\^\d+$|^\d*{variable}$'
    match = re.match(regex, expr)
    if match:
        # Extract the exponent of variable
        if f'{variable}^' in expr:
            exponent = int(expr.split(f'{variable}^')[-1])
        else:
            exponent = 1

        # Extract the coefficient of variable
        coefficient_str = expr.split(f'{variable}')[0]
        coefficient = int(coefficient_str) if coefficient_str else 1

        # Apply power rule: (coefficient * x^(exponent + 1)) / (exponent + 1)
        new_exponent = exponent + 1
        new_coefficient = coefficient / new_exponent

        # Construct result expression
        result = f'{new_coefficient}{variable}^{new_exponent}'

        return result
    else:
        return None
    
def integration_by_parts(expr, variable):
    regex = f"^.*{variable}(?:\\^.+|.+)?\\*.*{variable}(?:\\^.+|.+)?$"
    match = re.match(regex, expr)
    if match:

        # If exponent exists, get its value, else set exponent as 1
        exponent = int(expr.split("^")[-1]) if '^' in expr else 1

        # Extract u and v from expression
        u_expr, trig_func = expr.split('*')

        # Integrate v with respect to variable
        if trig_func == "sin":
            v_integrated_expr = f'cos({variable})' if exponent == 1 else f'cos({variable})^{exponent}'
        elif trig_func == "cos":
            v_integrated_expr = f'-sin({variable})' if exponent == 1 else f'-sin({variable})^{exponent}'

        # Calculate the derivative of u with respect to variable
        u_derived_expr = differentiate(u_expr, variable)

        # Apply integration by parts formula: ∫u*dv = u*v - ∫v*du
        u_times_v_integrated = f'{u_expr}({v_integrated_expr})'
        integral_v_integrated_times_du = integration(f'{v_integrated_expr}*{u_derived_expr}', variable)

        result = f'{u_times_v_integrated} - {integral_v_integrated_times_du}'
        return result
    else:
        return None

def differentiate(expr, variable):
    # Differentiate a simple power expression
    regex = f'^\\d*{variable}\^\d+$|^\d*{variable}$'
    match = re.match(regex, expr)
    if match:
        if f'{variable}^' in expr:
            exponent = int(expr.split(f'{variable}^')[-1])
        else:
            exponent = 1
        
        coefficient_str = expr.split(f'{variable}')[0]
        coefficient = int(coefficient_str) if coefficient_str else 1

        if exponent == 1:
            return str(coefficient)

        new_exponent = exponent - 1
        new_coefficient = coefficient * exponent

        result = f'{new_coefficient}{variable}^{new_exponent}'
        return result
    
def integration_sin_cos(expr, variable):
    regex = f'sin\\({variable}\\)\\*cos\\({variable}\\)'
    match = re.match(regex, expr)
    if match:
        return f'(1/2)sin^{2}({variable})'
    else:
        return None

def integration_by_substitution_auto(expr, variable):
    match = re.search(f'{variable}\^\d+', expr)
    if match:
        substitution_expr = match.group(0)
        new_variable = 'u'

        substituted_expr = expr.replace(variable, f'({substitution_expr})')

        substitution_derivative = differentiate(substitution_expr, new_variable)

        substituted_expr_times_derivative = f'{substituted_expr}*({substitution_derivative})'

        result = power_rule(substituted_expr_times_derivative, new_variable)

        if result:
            unsubstituted_result = result.replace(new_variable, variable)
            return unsubstituted_result



def integration_by_substitution_ln(expr, variable):
    pattern = r"(\d*)\*?" + variable + r"/\(" + variable + r"\^2 \+ 1\)"
    match = re.match(pattern, expr)
    
    if match:
        n = int(match.group(1)) if match.group(1) else 1
        result = f"{n} * ln|{variable}^2 + 1|"
        return result
    else:
        return None

def integration_by_substitution(expr, variable, substitution_expr, new_variable):
    # Replace variable with substitution expression in terms of the new variable
    substituted_expr = expr.replace(variable, f'({substitution_expr})')
    
    # Differentiate the substitution expression with respect to the new variable
    substitution_derivative = differentiate(substitution_expr, new_variable)
    
    # Multiply the substituted expression by the derivative of the substitution expression
    substituted_expr_times_derivative = f'{substituted_expr}*({substitution_derivative})'
    
    # Integrate the resulting expression using the power_rule
    result = power_rule(substituted_expr_times_derivative, new_variable)

    # Replace new_variable in the result with the original variable
    unsubstituted_result = result.replace(new_variable, variable)
    
    return unsubstituted_result

def partial_fractions(expr, variable):
    # Split the input expression into numerator and denominator
    numerator, denominator = expr.split("/")
    
    # Check if the denominator has distinct linear factors
    regex = f'\({variable}([+-]\d+)\)'
    match = re.findall(regex, denominator)
    
    if match:
        # Calculate the LCD of the polynomial fractions
        lcd = 1
        for m in match:
            lcd *= int(m)

        # Determine the partial fractions
        partial_list = []
        for m in match:
            # Divide the numerator by (variable - factor)
            division_expr = f'{variable}{m}'
            quotient, remainder = polynomial_division(numerator, division_expr)

            # Evaluate the remainder at x = factor
            constant = remainder.replace(variable, '-'+m)
            partial_expr = f'({constant})/{division_expr}'
            
            partial_list.append(partial_expr)

        # Integrate the sum of partial fractions
        result_parts = [power_rule(expr, variable) for expr in partial_list]
        result = " + ".join(result_parts)

        return result
    else:
        return None
    
def polynomial_division(numerator, denominator):
    # Convert the input strings into lists of coefficients
    num_coeff = [float(x) for x in re.findall('[\-]?\d+', numerator)]
    den_coeff = [float(x) for x in re.findall('[\-]?\d+', denominator)]

    quotient_coeffs = []
    while len(num_coeff) >= len(den_coeff):
        # Calculate the leading coefficient for the quotient
        leading_coeff = num_coeff[0] / den_coeff[0]
        quotient_coeffs.append(leading_coeff)

        # Subtract the product of the leading coefficient and the denominator from the numerator
        num_coeff = [num_coeff[i] - (leading_coeff * den_coeff[i]) for i in range(len(den_coeff))]
        num_coeff.pop(0)

    remainder_coeffs = num_coeff

    # Convert the lists of coefficients back to their polynomial representations
    quotient = ""
    remainder = ""

    for i, coeff in enumerate(quotient_coeffs):
        quotient += f'{coeff:+}x^{len(quotient_coeffs) - i - 1}'

    for i, coeff in enumerate(remainder_coeffs):
        remainder += f'{coeff:+}x^{len(remainder_coeffs) - i - 1}'

    return quotient, remainder

def find_lcd(match):
    def gcd(a, b):
        while b:
            a, b = b, a % b
        return a

    def lcm(a, b):
        return abs(a * b) // gcd(a, b)

    # Calculate the LCD of the polynomial fractions using their integer factors
    lcd = abs(int(match[0]))
    for m in match[1:]:
        lcd = lcm(lcd, abs(int(m)))

    return lcd

def find_integration_method(expr, variable):
    METHODS = [
        power_rule,
        integration_by_parts,
        integration_by_substitution_auto,
        partial_fractions if '/' in expr else None,
        integration_by_substitution_ln,
        integration_sin_cos,
    ]

    for method in METHODS:
        if method is None:
            continue
        result = method(expr, variable)
        if result is not None and isinstance(result, str):
            return result

    return None

def main_integration(expr, variable):
    # Remove whitespace
    expr = expr.replace(" ", "")

    # Check if expression contains only valid characters and variable
    valid_chars = set(variable + "+->*/^|()")
    if not all(c in valid_chars or c.isalnum() for c in expr):
        return "Invalid characters in the expression"

    # Call `find_integration_method` to try different integration methods
    result = find_integration_method(expr, variable)

    # If no suitable method works, try integrating terms using
    # special function rules from integrate_terms
    if result is None:
        terms = re.split(r'\s+', expr.strip())  # split expr into terms by whitespace
        integrated_terms = [integrate_terms(term) for term in terms]
        if all(term is not None for term in integrated_terms):
            result = " + ".join(integrated_terms)

    return result


def integrate_terms(term):
    rule, inner_func = check_function_types(term)
    result = ""

    if rule == "constant":
        constant = int(inner_func[0])
        result = f"{constant}x"
    elif rule == "x_to_power_n":
        n = int(inner_func[0][1:]) if inner_func[0] else 1
        result = f"x^({n + 1})/({n + 1})"
        if n == -1:
            result = f"ln|x|"
    elif rule == "sin":
        result = f"-cos({inner_func[0]})"
    elif rule == "cos":
        result = f"sin({inner_func[0]})"
    elif rule == "sec2":
        result = f"tan({inner_func[0]})"
    elif rule == "csc2":
        result = f"-cot({inner_func[0]})"
    elif rule == "sec_x_tan_x":
        result = f"sec({inner_func[0]})"
    elif rule == "csc_x_cot_x":
        result = f"-csc({inner_func[0]})"
    elif rule == "e_to_power_x":
        result = "e^x"
    elif rule == "a_to_power_x":
        a = int(inner_func[0])
        result = f"({a}^x)/ln({a})" if a != 1 else "x"
    elif rule == "ln_1_over_x":
        result = "ln|x|"
    elif rule == "asin":
        result = "asin(x)"
    elif rule == "atan":
        result = "atan(x)"
    elif rule == "asec":
        result = "asec(x)"

    return result

def check_function_types(func):
    rules = {
        "constant": r"^(\d+)$",
        "x_to_power_n": r"x(\^(-?\d+))?",
        "sin": r"sin\((.+)\)",
        "cos": r"cos\((.+)\)",
        "sec2": r"sec\^2\((.+)\)",
        "csc2": r"csc\^2\((.+)\)",
        "sec_x_tan_x": r"sec\((.+)\)tan\((.+)\)",
        "csc_x_cot_x": r"csc\((.+)\)cot\((.+)\)",
        "e_to_power_x": r"e\^x",
        "a_to_power_x": r"(\d+)\^x",
        "ln_1_over_x": r"1/\\|(\d)x",
        "asin": r"1/sqrt\(1-(x)\^2\)",
        "atan": r"1/\(x\^2+1\)",
        "asec": r"1/\\|x*sqrt\(x\^2-1\)"
    }
    for rule, pattern in rules.items():
        if re.match(pattern, func):
            return rule, re.match(pattern, func).groups()
    return None, None

def main():
    print("Integration Calculator")

    # Get user input for expression and variable
    expr = input("Enter expression: ")
    variable = input("Enter variable: ")

    # Call main_integration with the user input
    result = main_integration(expr, variable)

    print(f"Integration of {expr} with respect to {variable}: {result}")


if __name__ == "__main__":
    main()