def print_numbers(n: int):
    for i in range(1, n + 1):
        yield i

if __name__ == '__main__':
    two = print_numbers(2)

    print(next(two))
    print(next(two))
    print(next(two))