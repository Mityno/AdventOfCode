import bisect


def read_datas():
    seed = input().split()[-1]
    start = int(input().split()[-1])
    length = int(input().split()[-1])

    return seed, start, length


def get_password(seed: str, start: int, length: int):

    start -= 1
    last = start + length
    buffer = seed
    n = 0
    while len(buffer) < start + length:
        buffer += buffer[: 2 * n + 1][::-1]
        buffer = buffer[n:]
        start -= n
        print(len(buffer), start)
        n += 1

    return buffer[start : start + length]


def get_password_opt(seed: str, start: int, length: int):

    sum_of_ints: list[int] = []
    curr = 0
    for i in range(1, 15000000):
        curr += i
        sum_of_ints.append(curr)

    out: list[str] = []
    for index in range(start - 1, start + length - 1):
        while index >= len(seed):
            generated_index = index - len(seed) + 1
            n = bisect.bisect_left(sum_of_ints, generated_index)
            value = sum_of_ints[n - 1] if n > 0 else 0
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
