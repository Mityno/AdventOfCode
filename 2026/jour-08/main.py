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


def main():

    seed, start, length = read_datas()
    password = get_password(seed, start, length)
    print(password)

    password = get_password(seed, start + 100000000000000, length)
    print(password)


main()
