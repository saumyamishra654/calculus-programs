import re

def integration(expr, variable):
    valid_chars = variable + '+->*/^'
    for char in expr:
        if char not in valid_chars or char.isalnum():
            return 'Invalid characters in the expression'
            
    method_args = method_mapper.get(expr)
    
    if method_args is None:
        return 'Integration method not found'
    
    method, kwargs = method_args
    result = method(variable, **kwargs)
    return result if isinstance(result, str) else ''

def power_rule(variable, coefficient=1, exponent=1):
    new_exponent = exponent + 1
    new_coefficient = coefficient / new_exponent
    result = f'{new_coefficient}{variable}^{new_exponent}'
    return result

def integration_by_parts(variable, u_expr, trig_func):
    if trig_func == "sin":
        v_integrated_expr = f'cos({variable})'
    elif trig_func == "cos":
        v_integrated_expr = f'-sin({variable})'

    u_derived_expr = differentiate(u_expr)
    u_times_v_integrated = f'{u_expr}({v_integrated_expr})'
    integral_v_integrated_times_du = integration(f'{v_integrated_expr} * {u_derived_expr}', variable)
    result = f'{u_times_v_integrated} - {integral_v_integrated_times_du}'
    return result

def differentiate(expr, variable, coefficient=1, exponent=1):
    new_exponent = exponent - 1
    new_coefficient = coefficient, exponent
    result = f'{new_coefficient}{variable}^{new_exponent}'
    return result

def integration_by_substitution_auto(variable, substitution_expr="x^2"):
    new_variable = "u"
    substituted_expr = substitution_expr.replace(variable, f"({substitution_expr})")
    substitution_derivative = differentiate(substitution_expr)
    substituted_expr_times_derivative = f"({substituted_expr}) * ({substitution_derivative})"
    result = power_rule(substituted_expr_times_derivative, new_variable)
    if result:
        unsubstituted_result = result.replace(new_variable, variable)
        return unsubstituted_result


def integration_by_substitution_ln(variable, divisor_expr, coefficient=1):
    result = f"{coefficient} * ln|{divisor_expr}|"
    return result

def integration_by_substitution(expr, variable, substitution_expr, new_variable):
    substituted_expr = expr.replace(variable, f'({substitution_expr})')
    substitution_derivative = differentiate(substitution_expr, new_variable)
    substituted_expr_times_derivative = f'{substituted_expr}({substitution_derivative})'
    result = power_rule(substituted_expr_times_derivative, new_variable)
    unsubstituted_result = result.replace(new_variable, variable)
    return unsubstituted_result

def partial_fractions(expr, variable, numerator, denominator, distinct_factors):
    def str_to_coeffs(polynomial):
        coeffs = [float(x) for x in re.findall('[\-]?\d+', polynomial)]
        return coeffs

    numerator_coeffs = str_to_coeffs(numerator)
    denominator_coeffs = str_to_coeffs(denominator)

    lcd = 1
    for m in distinct_factors:
        lcd *= int(m)
        
    partial_list = []
    for m in distinct_factors:
        division_expr = f'{variable}{m}'
        quotient, remainder = polynomial_division(numerator_coeffs, denominator_coeffs)

        constant = remainder.replace(variable, '-'+m)
        partial_expr = f'({constant})/{division_expr}'
            
        partial_list.append(partial_expr)

    result_parts = [power_rule(expr, variable) for expr in partial_list]
    result = " + ".join(result_parts)
    return result

def polynomial_coeffs_to_str(coeffs):
    result = ""
    for i, coeff in enumerate(coeffs):
        result += f'{coeff:+}x^{len(coeffs) - i - 1}'
    return result

def polynomial_division(numerator_coeffs, denominator_coeffs):
    quotient_coeffs = []
    while len(numerator_coeffs) >= len(denominator_coeffs):
        leading_coeff = numerator_coeffs[0] / denominator_coeffs[0]
        quotient_coeffs.append(leading_coeff)

        numerator_coeffs = [numerator_coeffs[i] - (leading_coeff * denominator_coeffs[i])
                            for i in range(len(denominator_coeffs))]
        numerator_coeffs.pop(0)

    remainder_coeffs = numerator_coeffs

    quotient = polynomial_coeffs_to_str(quotient_coeffs)
    remainder = polynomial_coeffs_to_str(remainder_coeffs)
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

def integrate_terms(rule=None, constant=1, exponent=1, trig_func=None):
    if rule == "constant":
        result = f"{constant}x"
    elif rule == "x_to_power_n":
        n = exponent
        result = f"x^({n + 1})/({n + 1})"
        if n == -1:
            result = f"ln|x|"
    # Add more rules based on the provided rule argument
    return result

# Update the method_mapper dictionary with the 'integrate_terms' examples

def test_integration_funcs(method_mapper, variable):
    for expr, (method, kwargs) in method_mapper.items():
        try:
            result = method(variable, **kwargs)
            print(f"Integration result for {expr} with respect to {variable}: {result}")
        except Exception as e:
            print(f"Error in integrating {expr} with respect to {variable}: {e}")
        print("")

method_mapper = {
    "x^3": (power_rule, {"coefficient": 1, "exponent": 3}),
    "xsin(x)": (integration_by_parts, {"x", "x", "sin"}),
    "sin(x)cos(x)": (integration_sin_cos, {"trig_func_1": "sin", "trig_func_2": "cos"}),
    "x^4": (integration_by_substitution_auto, {"x", "x"}),
    "2x/(x^2 + 1)": (integration_by_substitution_ln, {"divisor_expr": "x^2 + 1", "coefficient": 2}),
    "4": (integrate_terms, {"rule": "constant", "constant": 4}),
}
# Test all the examples in the method_mapper dictionary
variable = "x"
test_integration_funcs(method_mapper, variable)