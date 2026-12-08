import math


def read_datas():
    seed = input().split()[-1]
    start = int(input().split()[-1])
    length = int(input().split()[-1])

    return seed, start, length


def get_password(seed: str, start: int, length: int):

    start -= 1
    buffer = seed
    n = 0
    while len(buffer) < start + length:
        buffer += buffer[: 2 * n + 1][::-1]
        buffer = buffer[n:]
        start -= n
        print(len(buffer), start)
        n += 1

    return buffer[start : start + length]


def get_group(k: int):
    return int((1 + math.sqrt(1 + 8 * k)) / 2) - 1


def get_password_opt(seed: str, start: int, length: int):

    out: list[str] = []
    for index in range(start - 1, start + length - 1):
        while index >= len(seed):
            generated_index = index - len(seed) + 1
            n = get_group(generated_index - 1)
            value = n * (n + 1) // 2
            shift = generated_index - value
            new_index = 2 * n - (shift - 1)
            index = new_index

        out.append(seed[index])

    return "".join(out)


def main():

    seed, start, length = read_datas()
    password = get_password_opt(seed, start, length)
    print(password)

    password = get_password_opt(seed, start + 100000000000000, length)
    print(password)


main()
