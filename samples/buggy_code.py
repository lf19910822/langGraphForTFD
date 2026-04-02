def divide(a, b):
    return a / b


def run_user_code(expr):
    return eval(expr)


if __name__ == "__main__":
    print(divide(10, 0))
    print(run_user_code("1 + 2"))
