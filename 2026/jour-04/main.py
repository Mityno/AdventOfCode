import sys


def read_datas():
    codes = list(sys.stdin.read().split())
    return codes


def check_seq_match(a: str, b: str):

    if a == b:
        return True

    for ca, cb in zip(a, b):
        if "?" in (ca, cb):
            continue
        if ca != cb:
            return False

    return True


def check_instructions(sequence: str, code: str):

    for start in range(0, len(code), len(sequence)):
        end = start + len(sequence)
        code_subseq = code[start:end]
        sequence = sequence[: len(code_subseq)]
        if not check_seq_match(sequence, code_subseq):
            return False

    return True


def fix_glob(sequence: str, code: str):

    sequence_lst = list(sequence)
    while "?" in sequence_lst:

        idx = sequence_lst.index("?")

        replacement = ""
        for other_char in code[idx :: len(sequence_lst)]:
            if other_char != "?":
                replacement = other_char
                break

        if not replacement:
            # Found no forced replacement, assign any char
            replacement = "a"

        sequence_lst[idx] = replacement

    return "".join(sequence_lst)


def get_min_instructions(code: str) -> int:

    n = len(code)
    for k in range(1, n + 1):
        sequence = code[:k]
        fixed_sequence = fix_glob(sequence, code)
        # print(sequence, fixed_sequence)
        if check_instructions(fixed_sequence, code):
            # print(k, sequence, fixed_sequence)
            return k
    return -1


def main():

    codes = read_datas()

    total_instructions = sum(get_min_instructions(code) for code in codes)
    print(total_instructions)

    barcode = "".join(codes)
    total_instructions = get_min_instructions(barcode)
    print(total_instructions)


main()
