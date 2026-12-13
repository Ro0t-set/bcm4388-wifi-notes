"""Try the four-index hypothesis without Apple hardware or files."""
import argparse


def model(mask=12):
    if not 0 <= mask <= 255:
        raise ValueError('Expected a byte')
    for index in range(4):
        yield index, 10 << (index + 1), (mask >> index) & 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mask', type=int, nargs='?', default=12)
    args = parser.parse_args()
    print('index  proposed_MHz  selected_bit')
    for i, mhz, bit in model(args.mask):
        print(f'{i:5}  {mhz:12}  {bit:12}')
