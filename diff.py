import re

def apply_product_rule(poly):
    match = re.search(r'\((.+)\)\*\((.+)\)', poly) #Checks for the pattern "(...)*(...)"

    if match and poly.startswith("("):
        factors = [match.group(1), match.group(2)]
        if len(factors) != 2:
             return find_derivative(poly)
        u, v = factors
        u_derivative = find_derivative(u)
        v_derivative = find_derivative(v)
        return f"(({u_derivative})({v}) + ({u})({v_derivative}))"
    else:
        return apply_quotient_rule(poly)
    
def apply_quotient_rule(poly):
    match = re.search(r'\((.+)\)/\((.+)\)', poly) #Checks for the pattern "(...)/(...)"

    if match and poly.startswith("("):
        factors = [match.group(1), match.group(2)]
        if len(factors) != 2:
            return find_derivative(poly)
        u, v = factors
        u_derivative = find_derivative(u)
        v_derivative = find_derivative(v)
        return f"(({u_derivative})({v}) - ({u})({v_derivative}))/(({v})^2)"
    else:
        return find_derivative(poly)

def find_derivative(poly, inner_func_multiplier=''):
    terms = re.split(r'\s+', poly.strip())
    derivatives = []

    for term in terms:
        term = term.strip()

        if term == "+" or term == "-":
            derivatives.append(term)

        elif term.startswith("sin(") and term.endswith(")"):
            inner_func = term[4:-1]
            derivatives.append(f"{apply_product_rule(inner_func)}cos({inner_func})")

        elif term.startswith("cos(") and term.endswith(")"):
            inner_func = term[4:-1]
            derivatives.append(f"-{apply_product_rule(inner_func)}sin({inner_func})")

        elif term.startswith("tan(") and term.endswith(")"):
            inner_func = term[4:-1]
            derivatives.append(f"{apply_product_rule(inner_func)}sec^2({inner_func})")

        elif term.startswith("sec(") and term.endswith(")"):
            inner_func = term[4:-1]
            derivatives.append(f"{apply_product_rule(inner_func)}sec({inner_func})tan({inner_func})")

        elif term.startswith("csc(") and term.endswith(")"):
            inner_func = term[4:-1]
            derivatives.append(f"-{apply_product_rule(inner_func)}csc({inner_func})cot({inner_func})")

        elif term.startswith("cot(") and term.endswith(")"):
            inner_func = term[4:-1]
            derivatives.append(f"-{apply_product_rule(inner_func)}csc^2({inner_func})")

        elif term.startswith("ln(") and term.endswith(")"):
            inner_func = term[3:-1]
            inner_function_derivative = find_derivative(inner_func, f"(1/{inner_func})")
            # Check if inner function is raised to a power
            if "^" in inner_func:
                # Extract the power
                power = int(inner_func.split("^")[-1])
                # Divide the coefficient of the derivative by the power
                inner_function_derivative = inner_function_derivative.replace(f"{power}*", f"{power//power}*")
            
            derivatives.append(inner_function_derivative)

        elif "^(" in term:
            a = term.split("^")[0]
            inner_func = term.split("^(")[1].split(")")[0]
            if a.isdigit():
                derivative = f"{term}*ln({a})*{apply_product_rule(inner_func)}"
                derivatives.append(derivative)
            elif a == "e":
                derivative = f"e^x*{apply_product_rule(inner_func)}"
                derivatives.append(derivative)
            elif a == "x":
                derivative = f"{term}*(ln(x)*{apply_product_rule(inner_func)} + {inner_func})/x)"
                derivatives.append(derivative)


        elif term[0].isdigit() and "x" in term or "x" in term:
            coef_power = term.split('x')

            if '^' in coef_power[1]:
                power = int(coef_power[1][1:])

                if coef_power[0].strip() == '':
                    coef = 1
                else:
                    coef = int(coef_power[0])

                new_power = power - 1
                new_coeff = coef * power

                if new_power == 0:
                    derivatives.append(f"{inner_func_multiplier}{new_coeff}")
                elif new_power == 1:
                    derivatives.append(f"{inner_func_multiplier}{new_coeff}x")
                else:
                    derivatives.append(f"{inner_func_multiplier}{new_coeff}x^{new_power}")
            else:
                if coef_power[0].strip() == '':
                    coef = 1
                else:
                    coef = int(coef_power[0])
                derivatives.append(f"{coef}{inner_func_multiplier}")
        elif term.strip().isdigit():
            derivatives.append("0")
    return ''.join(derivatives)

polynomial = input("Enter the polynomial: ")
penultimate = apply_product_rule(polynomial)

#Resolving signs of terms
penultimate = re.sub(r'\+\s-\s', '-', penultimate)#Replaces "+ -" with "-"
penultimate = re.sub(r'-\s-\s', '+', penultimate)#Replaces "- -" with "+"
penultimate = re.sub(r'\+-', '-', penultimate)#Replaces "+ -" with "-"
patterns = [r'\+1s', r'-1s', r'\+1c', r'-1c', r'-1t', r'\+1t', r'-1x', r'\+1x']
for pattern in patterns:
    penultimate = re.sub(pattern, lambda match: match.group(0).replace('1', ''), penultimate)
if penultimate.startswith("1s"):
    penultimate = penultimate.replace("1s", "s", 1)
elif penultimate.startswith("1c"):
    penultimate = penultimate.replace("1c", "c", 1)
elif penultimate.startswith("1t"):
    penultimate = penultimate.replace("1t", "t", 1)
elif penultimate.startswith("1x"):
    penultimate = penultimate.replace("1x", "x", 1)
    
print("The derivative of the polynomial is: ", penultimate)